from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import users_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.user_schemas import UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("")
async def get_all_users(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await users_controller.get_all_users(user, db)


@router.put("/{email}")
async def update_user(
    email: str,
    payload: UserUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await users_controller.update_user(email, payload, user, db)


@router.delete("/{email}")
async def delete_user(
    email: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await users_controller.delete_user(email, user, db)