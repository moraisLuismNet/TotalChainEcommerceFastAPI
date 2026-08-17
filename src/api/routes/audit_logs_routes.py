from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import audit_logs_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db

router = APIRouter(prefix="/auditlogs", tags=["Audit logs"])


@router.get("")
async def get_all(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await audit_logs_controller.get_all(user, db)


@router.get("/{entity_name}/{entity_id}")
async def get_by_entity(
    entity_name: str,
    entity_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await audit_logs_controller.get_by_entity(entity_name, entity_id, user, db)