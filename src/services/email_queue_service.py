from datetime import datetime
from typing import Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.email_queue_repository import EmailQueueRepository
from src.domain.schemas.mappers import email_queue_dto


class EmailQueueService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = EmailQueueRepository(db)

    async def get_all_email_queues(self) -> List[Any]:
        items = await self.repository.get_all()
        return [email_queue_dto(item) for item in items]

    async def get_email_queue(self, queue_id: int) -> Optional[Any]:
        return await self.repository.get_by_id(queue_id)

    async def post_email_queue(self, data: dict) -> Any:
        queue = await self.repository.create(
            {
                "ToEmail": data["ToEmail"],
                "Subject": data.get("Subject", ""),
                "Body": data.get("Body", ""),
                "EmailType": data.get("EmailType", "General"),
                "ScheduledSendTime": data.get("ScheduledSendTime", datetime.utcnow()),
                "OrderId": data.get("OrderId"),
                "ErrorMessage": data.get("ErrorMessage") or "",
                "SentAt": data.get("SentAt"),
            }
        )
        return queue

    async def put_email_queue(self, queue_id: int, data: dict) -> Optional[Any]:
        return await self.repository.update(queue_id, data)

    async def delete_email_queue(self, queue_id: int) -> bool:
        return await self.repository.delete(queue_id)