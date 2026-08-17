from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.services.audit_log_service import AuditLogService


async def get_all(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        logs = await AuditLogService(db).get_all()
        return ResponseHelper.success(logs, "Audit logs retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve audit logs", error, 500)


async def get_by_entity(
    entity_name: str,
    entity_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        logs = await AuditLogService(db).get_by_entity(entity_name, entity_id)
        return ResponseHelper.success(logs, "Audit logs by entity")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve audit logs", error, 500)