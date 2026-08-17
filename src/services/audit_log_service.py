from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.audit_log_repository import AuditLogRepository
from src.domain.schemas.mappers import audit_log_dto


class AuditLogService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = AuditLogRepository(db)

    async def add(
        self,
        entity_name: str,
        entity_id: str,
        action: str,
        old_values: Optional[str] = None,
        new_values: Optional[str] = None,
        changed_by: str = "system",
    ) -> Any:
        return await self.repository.create(
            {
                "EntityName": entity_name,
                "EntityId": str(entity_id),
                "Action": action,
                "OldValues": old_values,
                "NewValues": new_values,
                "ChangedBy": changed_by,
            }
        )

    async def get_all(self):
        logs = await self.repository.get_all()
        return [audit_log_dto(item) for item in logs]

    async def get_by_entity(self, entity_name: str, entity_id: str):
        logs = await self.repository.get_by_entity(entity_name, entity_id)
        return [audit_log_dto(item) for item in logs]