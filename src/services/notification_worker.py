import asyncio
import logging

from src.core.config.database import AsyncSessionLocal
from src.services.notification_service import NotificationService

logger = logging.getLogger(__name__)

CHECK_INTERVAL_SECONDS = 15


async def _process_pending_notifications() -> None:
    session = AsyncSessionLocal()
    try:
        await NotificationService(session).process_pending()
        await session.commit()
    finally:
        await session.close()


async def notification_worker() -> None:
    while True:
        try:
            await _process_pending_notifications()
        except asyncio.CancelledError:
            raise
        except Exception as error:
            logger.error("Notification worker error: %s", error)
        await asyncio.sleep(CHECK_INTERVAL_SECONDS)