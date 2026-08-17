from typing import Any, Dict, Optional

from src.clients.openwa_client import OpenWAClient
from src.core.config.settings import settings


class OpenWAHelper:
    def __init__(self):
        self.client = OpenWAClient()

    async def get_link_info(self) -> Dict[str, Any]:
        effective_id = await self.client.resolve_effective_session_id()
        await self.client.ensure_session_active(effective_id)
        qr = await self.client.get_qr(effective_id)
        if qr is None:
            return {"qrCode": None, "baseUrl": settings.openwa_normalized_url, "sessionId": effective_id}
        return {"qrCode": qr, "baseUrl": settings.openwa_normalized_url, "sessionId": effective_id}

    async def get_session_status(self) -> Dict[str, Any]:
        effective_id = await self.client.resolve_effective_session_id()
        return await self.client.get_session_status(effective_id)