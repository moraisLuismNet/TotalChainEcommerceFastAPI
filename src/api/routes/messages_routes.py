from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import messages_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.get("")
async def get_all_messages(
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await messages_controller.get_all_messages(user, db)


@router.post("")
async def send_message(
    payload: messages_controller.MessageSendBody,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await messages_controller.send_message(payload, db)


@router.post("/link")
async def link_device(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await messages_controller.link_device(db)


@router.get("/session-status")
async def get_session_status(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await messages_controller.get_session_status(db)