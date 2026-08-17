from typing import Any, Optional

from fastapi import Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import email_queue_dto
from src.services.email_queue_service import EmailQueueService


class SendMailBody(BaseModel):
    model_config = ConfigDict(extra="ignore")

    to: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    ToEmail: Optional[str] = None
    Subject: Optional[str] = None
    Body: Optional[str] = None

    def to_email(self) -> str:
        return self.ToEmail or self.to or ""

    def subject_value(self) -> str:
        return self.Subject or self.subject or ""

    def body_value(self) -> str:
        return self.Body or self.body or ""


async def get_all_mails(
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        if not user:
            return ResponseHelper.error("Not authenticated", None, 401)
        queues = await EmailQueueService(db).get_all_email_queues()
        if (user.get("role") or "") == "Admin":
            return ResponseHelper.success(queues, "All email queues retrieved")
        own_mails = [queue for queue in queues if queue.get("ToEmail") == user.get("email")]
        return ResponseHelper.success(own_mails, "Your emails retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve emails", error, 500)


async def send_mail(payload: SendMailBody, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        queue = await EmailQueueService(db).post_email_queue(
            {
                "ToEmail": payload.to_email(),
                "Subject": payload.subject_value(),
                "Body": payload.body_value(),
            }
        )
        return ResponseHelper.success(email_queue_dto(queue), "Mail queued for sending", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to queue mail", error, 400)