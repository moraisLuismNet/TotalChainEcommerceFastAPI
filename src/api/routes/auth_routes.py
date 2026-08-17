from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import auth_controller
from src.core.config.database import get_db
from src.domain.schemas.user_schemas import LoginRequest

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
async def register(
    payload: auth_controller.RegisterBody,
    db: AsyncSession = Depends(get_db),
):
    return await auth_controller.register(payload, db)


@router.post("/login")
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    return await auth_controller.login(payload, db)