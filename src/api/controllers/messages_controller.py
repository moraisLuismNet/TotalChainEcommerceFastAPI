from typing import Any

import asyncio
import re

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.clients.openwa_client import OpenWAClient
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import notification_dto
from src.services.notification_service import NotificationService


class MessageSendBody(BaseModel):
    OrderId: int
    PhoneNumber: str
    CustomerName: str


def _phone_matches(message_phone: str, user_phone: str) -> bool:
    def digits(value: str) -> str:
        return re.sub(r"\D", "", value or "")

    a = digits(message_phone)
    b = digits(user_phone)
    if not a or not b:
        return False
    if a == b:
        return True
    if a.startswith("34") and a[2:] == b:
        return True
    if b.startswith("34") and b[2:] == a:
        return True
    return False


async def get_all_messages(
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        service = NotificationService(db)
        messages = await service.repository.get_all()
        if (user.get("role") or "") == "Admin":
            return ResponseHelper.success(
                [notification_dto(message) for message in messages], "Messages retrieved"
            )
        user_phone = (user.get("phone_number") or user.get("phone") or "").strip()
        if not user_phone:
            from src.domain.repositories.user_repository import UserRepository

            record = await UserRepository(db).get_by_email(user.get("email") or "")
            user_phone = (record.PhoneNumber or "") if record else ""
        own = [
            message
            for message in messages
            if user_phone and _phone_matches(message.PhoneNumber, user_phone)
        ]
        return ResponseHelper.success([notification_dto(message) for message in own], "Messages retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve messages", error, 500)


async def send_message(payload: MessageSendBody, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        await NotificationService(db).schedule_delivery_notification(
            payload.OrderId, payload.PhoneNumber, payload.CustomerName
        )
        return ResponseHelper.success(None, "Message scheduled", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to send message", error, 400)


async def link_device(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        openwa = OpenWAClient()
        effective_id = await openwa.resolve_effective_session_id()
        status = await openwa.get_session_status(effective_id)
        if (status or {}).get("status") == "ready":
            return ResponseHelper.success(
                {"status": "ready", "phone": status.get("phone")},
                "Session already linked",
            )
        await openwa.ensure_session_active(effective_id)
        qr = None
        for _ in range(6):
            qr = await openwa.get_qr(effective_id)
            if qr is not None:
                break
            await asyncio.sleep(1)
        if qr is None:
            return ResponseHelper.success(
                {"status": (status or {}).get("status") or "starting", "qrCode": None},
                "Session starting. Refresh and try again in a moment.",
            )
        return ResponseHelper.success(qr, "Device linking info")
    except Exception as error:
        return ResponseHelper.error("Failed to get device link", error, 400)


async def get_session_status(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        openwa = OpenWAClient()
        effective_id = await openwa.resolve_effective_session_id()
        status = await openwa.get_session_status(effective_id)
        return ResponseHelper.success(status, "Session status")
    except Exception as error:
        return ResponseHelper.error("Failed to get session status", error, 400)