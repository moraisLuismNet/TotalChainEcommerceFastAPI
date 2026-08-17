from datetime import datetime
from typing import Optional

from sqlalchemy import and_, select

from src.domain.models import NotificationQueue
from src.domain.repositories.base import BaseRepository


class NotificationRepository(BaseRepository):
    model = NotificationQueue
    pk_attr = "NotificationQueueId"

    async def get_all(self):
        statement = select(NotificationQueue).order_by(NotificationQueue.CreatedAt.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_scheduled_ready(self):
        statement = (
            select(NotificationQueue)
            .where(
                and_(
                    NotificationQueue.Status == "Pending",
                    NotificationQueue.ScheduledAt <= datetime.utcnow(),
                )
            )
            .order_by(NotificationQueue.ScheduledAt.asc())
        )
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_by_id(self, queue_id: int) -> Optional[NotificationQueue]:
        return await self.db.get(NotificationQueue, queue_id)