from sqlalchemy import and_, select

from src.domain.models import AuditLog
from src.domain.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository):
    model = AuditLog
    pk_attr = "Id"

    async def get_all(self):
        statement = select(AuditLog).order_by(AuditLog.ChangedAt.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_by_entity(self, entity_name: str, entity_id: str):
        statement = (
            select(AuditLog)
            .where(and_(AuditLog.EntityName == entity_name, AuditLog.EntityId == entity_id))
            .order_by(AuditLog.ChangedAt.desc())
        )
        return list((await self.db.execute(statement)).scalars().unique().all())