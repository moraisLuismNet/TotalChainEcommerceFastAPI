import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.clients.stripe_client import StripeClient
from src.domain.repositories.order_repository import OrderRepository
from src.domain.repositories.user_repository import UserRepository
from src.services.notification_service import NotificationService
from src.services.order_service import OrderService
from src.services.shipment_service import ShipmentService

logger = logging.getLogger(__name__)


class StripeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.client = StripeClient()
        self.order_repository = OrderRepository(db)
        self.user_repository = UserRepository(db)

    async def create_checkout_session(self, request: Dict[str, Any]) -> Dict[str, Any]:
        return await self.client.create_checkout_session(request)

    async def confirm_payment(self, session_id: str) -> Optional[int]:
        session = await self.client.retrieve_session(session_id)
        if session is None or session.get("payment_status") != "paid":
            return None
        user_email = (session.get("metadata") or {}).get("user_email")
        if not user_email:
            return None
        try:
            order = await OrderService(self.db).create_order_from_cart(
                user_email, stripe_session_id=session_id
            )
            if order is None:
                return None
            if (order.Status or "").lower() == "completed":
                return order.IdOrder
            await OrderService(self.db).clear_cart_after_payment(order.IdOrder)
            await self.after_payment_confirmed(order.IdOrder, user_email)
            return order.IdOrder
        except Exception as error:
            logger.error("Payment confirm pipeline failed: %s", error)
            candidates = await self.order_repository.get_by_user_email(user_email)
            if candidates:
                recent = candidates[0]
                created = recent.CreatedAt or recent.OrderDate
                if created and (datetime.utcnow() - created) < timedelta(minutes=10):
                    return recent.IdOrder
            return None

    async def handle_webhook(self, raw_json: str) -> bool:
        try:
            event = json.loads(raw_json)
        except Exception:
            return False
        event_type = event.get("type")
        if event_type == "checkout.session.completed":
            data = event.get("data", {}).get("object", {})
            if data.get("payment_status") == "paid":
                user_email = (data.get("metadata") or {}).get("user_email")
                if user_email:
                    try:
                        order = await OrderService(self.db).create_order_from_cart(
                            user_email, stripe_session_id=data.get("id")
                        )
                        if order is not None and (order.Status or "").lower() != "completed":
                            await OrderService(self.db).clear_cart_after_payment(order.IdOrder)
                            await self.after_payment_confirmed(order.IdOrder, user_email)
                    except Exception as error:
                        logger.error("Webhook processing failed: %s", error)
        return True

    async def after_payment_confirmed(self, order_id: int, user_email: str) -> None:
        try:
            user = await self.user_repository.get_by_email(user_email)
            destination_address = (user.Address if user and user.Address else None) or user_email
            phone_number = user.PhoneNumber if user else None
            await ShipmentService(self.db).create_shipment(order_id, user_email, destination_address)
            if phone_number:
                customer_name = user_email.split("@")[0].capitalize() if user_email else "Customer"
                await NotificationService(self.db).schedule_delivery_notification(
                    order_id, phone_number, customer_name
                )
                await self.db.flush()
        except Exception as error:
            logger.error("Post-payment notifications failed: %s", error)