from typing import Any, Dict, Optional
import re

from src.clients.http_client import ExternalServiceClient
from src.core.config.settings import settings

_cached_effective_id: Optional[str] = None


class OpenWAClient:
    def __init__(self):
        self.base_url = settings.openwa_normalized_url.rstrip("/")
        self.session_id = settings.OPENWA_SESSION_ID or "totalchainecommerce-session"
        self.api_key = settings.OPENWA_API_KEY

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        return headers

    def _client(self) -> ExternalServiceClient:
        return ExternalServiceClient(self.base_url, headers=self._headers())

    @staticmethod
    def _normalize_phone(phone_number: str) -> str:
        digits = re.sub(r"\D", "", phone_number or "")
        if digits.startswith("00"):
            digits = digits[2:]
        country_code = settings.WHATSAPP_DEFAULT_COUNTRY_CODE
        if country_code and not digits.startswith(country_code):
            digits = f"{country_code}{digits}"
        return digits

    async def resolve_effective_session_id(self) -> str:
        global _cached_effective_id
        if _cached_effective_id:
            try:
                status = await self.get_session_status(_cached_effective_id)
            except Exception:
                status = None
            if status is not None and status.get("id") == _cached_effective_id:
                return _cached_effective_id
            _cached_effective_id = None
        client = self._client()
        response = await client.post("/sessions", data={"name": self.session_id})
        effective_id = None
        if 200 <= response.status_code < 300 or response.status_code == 409:
            try:
                body = response.json()
                effective_id = body.get("id") or body.get("sessionId")
            except Exception:
                effective_id = None
        if not effective_id:
            list_response = await client.get("/sessions")
            try:
                sessions = list_response.json()
                if isinstance(sessions, list):
                    for session in sessions:
                        if session.get("name") == self.session_id:
                            effective_id = session.get("id")
                            break
                elif isinstance(sessions, dict):
                    for session in sessions.get("sessions", []):
                        if session.get("name") == self.session_id:
                            effective_id = session.get("id")
                            break
            except Exception:
                effective_id = None
        _cached_effective_id = effective_id or self.session_id
        return _cached_effective_id

    async def ensure_session_active(self, effective_id: str) -> bool:
        client = self._client()
        response = await client.post(f"/sessions/{effective_id}/start")
        return response.status_code < 300 or response.status_code == 400

    async def get_qr(self, effective_id: str) -> Optional[Dict[str, Any]]:
        client = self._client()
        response = await client.get(f"/sessions/{effective_id}/qr")
        if response.status_code < 300:
            try:
                return response.json()
            except Exception:
                return {"qrCode": response.text}
        return None

    async def get_session_status(self, effective_id: str) -> Optional[Dict[str, Any]]:
        client = self._client()
        response = await client.get(f"/sessions/{effective_id}")
        if response.status_code == 404:
            return {"status": "disconnected", "phone": None}
        if response.status_code >= 400:
            raise Exception(f"OpenWA error: {response.text[:500]}")
        try:
            return response.json()
        except Exception:
            return {"raw": response.text}

    async def send_text(self, effective_id: str, phone_number: str, message: str) -> bool:
        client = self._client()
        chat_id = f"{self._normalize_phone(phone_number)}@c.us"
        payload = {"chatId": chat_id, "text": message}
        response = await client.post(f"/sessions/{effective_id}/messages/send-text", data=payload)
        return response.status_code < 300