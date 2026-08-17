import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import set_committed_value

from src.core.config.settings import settings
from src.domain.repositories.cart_repository import CartRepository
from src.domain.repositories.order_repository import OrderRepository
from src.domain.schemas.mappers import order_dto
from src.services.audit_log_service import AuditLogService
from src.services.kardex_service import KardexService

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = OrderRepository(db)
        self.cart_repository = CartRepository(db)
        self.kardex_service = KardexService(db)
        self.audit_service = AuditLogService(db)
        self.completion_guards = set()
        self.cancellation_guards = set()

    def _normalize(self, email: str) -> str:
        return (email or "").strip().lower()

    async def create_order_from_cart(
        self,
        email: str,
        payment_method: str = "Credit Card",
        changed_by: Optional[str] = "system",
        stripe_session_id: Optional[str] = None,
    ) -> Optional[Any]:
        normalized = self._normalize(email)
        if stripe_session_id:
            existing = await self.repository.get_by_stripe_session_id(stripe_session_id)
            if existing is not None:
                return existing
        cart = await self.cart_repository.get_active_cart_with_details(normalized)
        if cart is None:
            raise ValueError("No active cart found")
        cart_details = await self.cart_repository.details_by_cart(cart.IdCart)
        if not cart_details:
            raise ValueError("Cart is empty")

        total = sum(float(detail.Price) * detail.Amount for detail in cart_details)
        if total <= 0:
            raise ValueError("Cart total must be greater than 0")

        order = await self.repository.create(
            {
                "OrderDate": datetime.utcnow(),
                "PaymentMethod": payment_method,
                "Total": total,
                "UserEmail": normalized,
                "CartId": cart.IdCart,
                "Status": "pending",
                "StripeSessionId": stripe_session_id,
            }
        )
        await self.db.flush()

        from src.domain.models import OrderDetail

        order_details = []
        for detail in cart_details:
            order_detail = OrderDetail(
                OrderId=order.IdOrder,
                ProductId=detail.ProductId,
                Amount=detail.Amount,
                Price=detail.Price,
            )
            set_committed_value(order_detail, "Product", None)
            self.db.add(order_detail)
            order_details.append(order_detail)
        await self.db.flush()

        set_committed_value(order, "OrderDetails", order_details)
        await self.audit_service.add("Order", order.IdOrder, "Added", None, json.dumps(order_dto(order)), changed_by)
        return order

    async def clear_cart_after_payment(self, order_id: int) -> None:
        if order_id in self.completion_guards:
            return
        self.completion_guards.add(order_id)
        try:
            order = await self.repository.get_by_id(order_id)
            if order is None:
                raise ValueError(f"Order {order_id} not found")
            if order.Status == "completed":
                return
            if order.CartId is None:
                return
            await self.cart_repository.delete_details(order.CartId)
            cart = await self.cart_repository.get_by_user_email(order.UserEmail)
            if cart is not None:
                cart.Enabled = True
                cart.TotalPrice = 0
            order.Status = "completed"
            await self.db.flush()

            order_details = await self.repository.details_by_order(order.IdOrder)
            for detail in order_details:
                await self.kardex_service.register_exit(detail.ProductId, detail.Amount)
            await self.db.flush()

            try:
                await self._send_confirmation_email(order, order_details)
            except Exception as error:
                logger.error("Confirmation email failed: %s", error)

            for detail in order_details:
                try:
                    await self._check_low_stock(detail.ProductId, detail.Product.MinStock if detail.Product else None)
                except Exception as error:
                    logger.error("Low stock check failed: %s", error)

            await self.audit_service.add("Order", order_id, "Completed", None, None, "system")
        finally:
            self.completion_guards.discard(order_id)

    async def _send_confirmation_email(self, order: Any, details: List[Any]) -> None:
        from src.services.email_service import EmailService

        rows_html = ""
        for detail in details:
            product_name = getattr(detail, "ProductName", None) or detail.ProductId
            rows_html += (
                f"<tr><td>{product_name}</td><td>{detail.Amount}</td>"
                f"<td>{float(detail.Price):.2f}</td><td>{float(detail.Price) * detail.Amount:.2f}€</td></tr>"
            )
        body = (
            f"<h2>Order Confirmation #{order.IdOrder}</h2>"
            f"<p>Thank you for your purchase!</p>"
            f"<table border='1'><thead><tr><th>Product</th><th>Amount</th><th>Price</th><th>Total</th></tr></thead>"
            f"<tbody>{rows_html}</tbody></table>"
            f"<h3>Total: {float(order.Total):.2f}€</h3>"
        )
        await EmailService(self.db).send_email_async(
            order.UserEmail,
            f"Order Confirmation #{order.IdOrder}",
            body,
            "OrderConfirmation",
            order.IdOrder,
        )

    async def _check_low_stock(self, product_id: str, min_stock: Optional[int]) -> None:
        from src.domain.repositories.product_repository import ProductRepository
        from src.services.email_service import EmailService

        repository = ProductRepository(self.db)
        current = await repository.get_pure_stock_total(product_id)
        threshold = min_stock if min_stock is not None else 5
        if current <= threshold:
            product = await repository.get_plain_by_id(product_id)
            name = product.Name if product else product_id
            body = (
                f"<h2>Low Stock Alert</h2>"
                f"<p>Product <b>{name}</b> (ID: {product_id}) is running low.</p>"
                f"<p>Current stock: <b>{current}</b></p>"
                f"<p>Minimum stock threshold: <b>{threshold}</b></p>"
            )
            await EmailService(self.db).send_email_async(
                settings.EMAIL_ADMIN_EMAIL, f"Low Stock Alert: {name}", body, "LowStock", None
            )

    async def cancel_order(self, order_id: int, user_email: str) -> Dict[str, Any]:
        normalized = self._normalize(user_email)
        guard_key = f"{normalized}_{order_id}"
        if guard_key in self.cancellation_guards:
            return {"success": False, "message": "Cancellation already in progress"}
        self.cancellation_guards.add(guard_key)
        try:
            order = await self.repository.get_by_id(order_id)
            if order is None:
                raise ValueError("Order not found")
            if self._normalize(order.UserEmail) != normalized:
                raise ValueError("Order does not belong to this user")
            order_details = await self.repository.details_by_order(order.IdOrder)
            if not order_details:
                raise ValueError("Order details not found")
            for detail in order_details:
                set_committed_value(detail, "Product", None)
            set_committed_value(order, "OrderDetails", order_details)
            old_order = order_dto(order)

            cart = await self.cart_repository.get_active_cart(normalized)
            if cart is None:
                cart = await self.cart_repository.create(
                    {"UserEmail": normalized, "TotalPrice": 0, "Enabled": True}
                )
            await self.db.flush()

            await self.cart_repository.delete_details(cart.IdCart)
            cart.TotalPrice = 0

            from src.domain.models import CartDetail

            aggregated: Dict[str, int] = {}
            for detail in order_details:
                aggregated[detail.ProductId] = aggregated.get(detail.ProductId, 0) + detail.Amount
            for product_id, amount in aggregated.items():
                unit_price = next(
                    (float(d.Price) for d in order_details if d.ProductId == product_id), 0
                )
                self.db.add(
                    CartDetail(
                        CartId=cart.IdCart,
                        ProductId=product_id,
                        Amount=amount,
                        Price=unit_price,
                    )
                )
            await self.db.flush()
            cart.TotalPrice = round(
                sum(
                    float(d.Price) * d.Amount
                    for d in (await self.cart_repository.details_by_cart(cart.IdCart))
                ),
                2,
            )

            await self.repository.delete_details(order.IdOrder)
            await self.repository.delete(order.IdOrder)
            await self.audit_service.add("Order", order_id, "Cancelled", json.dumps(old_order), None, normalized)
            return {
                "orderId": order_id,
                "itemsRestored": len(order_details),
                "cartId": cart.IdCart,
            }
        finally:
            self.cancellation_guards.discard(guard_key)

    async def get_by_user_email(self, email: str) -> List[Any]:
        orders = await self.repository.get_by_user_email(self._normalize(email))
        return [order_dto(o) for o in orders]

    async def get_all(self) -> List[Any]:
        orders = await self.repository.get_all_orders()
        return [order_dto(o) for o in orders]

    async def get_by_id(self, order_id: int) -> Optional[Any]:
        return await self.repository.get_by_id(order_id)