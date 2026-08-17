import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.clients.brevo_client import BrevoClient
from src.core.config.database import AsyncSessionLocal
from src.services.email_queue_service import EmailQueueService

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db
        self.brevo = BrevoClient()

    async def _queue_into(self, payload: dict) -> None:
        session = None
        try:
            if self.db is not None:
                await EmailQueueService(self.db).post_email_queue(payload)
                await self.db.flush()
            else:
                session = AsyncSessionLocal()
                await EmailQueueService(session).post_email_queue(payload)
                await session.commit()
        finally:
            if session is not None:
                await session.close()

    async def send_email_async(
        self,
        to_email: str,
        subject: str,
        body: str,
        email_type: str = "General",
        order_id: Optional[int] = None,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
    ) -> bool:
        sent = False
        try:
            sent = await self.brevo.send_email(to_email, subject, body, from_email, from_name)
        except Exception as error:
            logger.error("Email send failed, queueing: %s", error)
        await self._queue_into(
            {
                "ToEmail": to_email,
                "Subject": subject,
                "Body": body,
                "EmailType": email_type or "General",
                "ScheduledSendTime": datetime.utcnow(),
                "OrderId": order_id,
                "ErrorMessage": "",
                "SentAt": datetime.utcnow() if sent else None,
            }
        )
        return sent

    async def send_email_internal(self, queue: object) -> None:
        ok = await self.brevo.send_email(queue.ToEmail, queue.Subject, queue.Body)
        if not ok:
            raise RuntimeError("Failed to send email via Brevo")