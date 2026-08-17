from datetime import datetime
from typing import Optional

from sqlalchemy import and_, select

from src.domain.models import EmailQueue
from src.domain.repositories.base import BaseRepository


class EmailQueueRepository(BaseRepository):
    model = EmailQueue
    pk_attr = "IdEmailQueue"

    async def get_all(self):
        statement = select(EmailQueue).order_by(EmailQueue.CreatedAt.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_by_id(self, queue_id: int) -> Optional[EmailQueue]:
        return await self.db.get(EmailQueue, queue_id)

    async def get_pending_ready(self, limit: int = 10):
        statement = (
            select(EmailQueue)
            .where(
                and_(
                    EmailQueue.SentAt.is_(None),
                    EmailQueue.ScheduledSendTime <= datetime.utcnow(),
                )
            )
            .order_by(EmailQueue.CreatedAt.asc())
            .limit(limit)
        )
        return list((await self.db.execute(statement)).scalars().unique().all())