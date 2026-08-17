import logging
from datetime import datetime, timedelta
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from src.clients.openwa_client import OpenWAClient
from src.domain.models import NotificationQueue
from src.domain.repositories.notification_repository import NotificationRepository

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = NotificationRepository(db)
        self.openwa = OpenWAClient()

    async def schedule_delivery_notification(
        self, order_id: int, phone_number: str, customer_name: str
    ) -> List[NotificationQueue]:
        delays = [0, 1, 2]
        messages = [
            f"Hello {customer_name}, your order #{order_id} is out for delivery!",
            f"Hello {customer_name}, your order #{order_id} is in transit!",
            f"Hello {customer_name}, your order #{order_id} has been delivered! Enjoy your purchase!",
        ]
        now = datetime.utcnow()
        created = []
        for index, delay in enumerate(delays):
            queue = await self.repository.create(
                {
                    "PhoneNumber": phone_number,
                    "Message": messages[index],
                    "OrderId": order_id,
                    "Status": "Pending",
                    "RetryCount": 0,
                    "CreatedAt": now,
                    "ScheduledAt": now + timedelta(minutes=delay),
                }
            )
            created.append(queue)
        return created

    async def process_pending(self) -> None:
        items = await self.repository.get_scheduled_ready()
        if not items:
            return
        try:
            effective_id = await self.openwa.resolve_effective_session_id()
            status = await self.openwa.get_session_status(effective_id)
        except Exception as error:
            logger.error("OpenWA session setup failed: %s", error)
            return
        if (status or {}).get("status") != "ready":
            logger.info("WhatsApp session not ready (%s), skipping sends", (status or {}).get("status"))
            return
        for queue in items:
            try:
                ok = await self.openwa.send_text(effective_id, queue.PhoneNumber, queue.Message)
                if ok:
                    queue.Status = "Sent"
                    queue.SentAt = datetime.utcnow()
                    queue.ErrorMessage = None
                else:
                    queue.RetryCount = (queue.RetryCount or 0) + 1
                    queue.ErrorMessage = "Send failed"[:500]
                    if queue.RetryCount >= 3:
                        queue.Status = "Failed"
            except Exception as error:
                queue.RetryCount = (queue.RetryCount or 0) + 1
                queue.ErrorMessage = str(error)[:500]
                if queue.RetryCount >= 3:
                    queue.Status = "Failed"
            await self.db.flush()