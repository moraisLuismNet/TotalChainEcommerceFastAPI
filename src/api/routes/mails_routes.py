from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import mails_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db

router = APIRouter(prefix="/mails", tags=["Mails"])


@router.get("")
async def get_all_mails(
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await mails_controller.get_all_mails(user, db)


@router.post("")
async def send_mail(
    payload: mails_controller.SendMailBody,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await mails_controller.send_mail(payload, db)