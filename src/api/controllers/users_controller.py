from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import user_dto
from src.domain.schemas.user_schemas import UserUpdate
from src.services.user_service import UserService


async def get_all_users(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        users = await UserService(db).get_all()
        return ResponseHelper.success(users, "Users retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve users", error, 500)


async def delete_user(
    email: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        deleted = await UserService(db).delete(email, user.get("email") or "system")
        if not deleted:
            return ResponseHelper.error("User not found", None, 404)
        return ResponseHelper.no_content()
    except Exception as error:
        return ResponseHelper.error("Failed to delete user", error, 500)


async def update_user(
    email: str,
    payload: UserUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        updated = await UserService(db).update(email, payload.model_dump(exclude_none=True), user.get("email") or "system")
        if updated is None:
            return ResponseHelper.error("User not found", None, 404)
        return ResponseHelper.success(user_dto(updated), "User updated successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to update user", error, 500)