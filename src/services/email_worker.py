import asyncio
import logging
from datetime import datetime

from src.core.config.database import AsyncSessionLocal
from src.domain.repositories.email_queue_repository import EmailQueueRepository
from src.services.email_service import EmailService

logger = logging.getLogger(__name__)

CHECK_INTERVAL_SECONDS = 300


async def _process_pending_emails() -> None:
    session = AsyncSessionLocal()
    try:
        repository = EmailQueueRepository(session)
        items = await repository.get_pending_ready(limit=10)
        if not items:
            return
        service = EmailService()
        for item in items:
            try:
                await service.send_email_internal(item)
                item.SentAt = datetime.utcnow()
                item.ErrorMessage = ""
            except Exception as error:
                item.ErrorMessage = f"Failed at {datetime.utcnow().isoformat()}: {error}"[:1000]
            await session.flush()
        await session.commit()
    finally:
        await session.close()


async def email_worker() -> None:
    while True:
        try:
            await _process_pending_emails()
        except asyncio.CancelledError:
            raise
        except Exception as error:
            logger.error("Email worker error: %s", error)
        await asyncio.sleep(CHECK_INTERVAL_SECONDS)