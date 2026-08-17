from typing import Optional

from src.clients.http_client import ExternalServiceClient
from src.core.config.settings import settings


class BrevoClient:
    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
    ) -> bool:
        client = ExternalServiceClient(
            "https://api.brevo.com",
            headers={
                "api-key": settings.EMAIL_BREVO_API_KEY,
                "accept": "application/json",
                "content-type": "application/json",
            },
        )
        payload = {
            "sender": {
                "email": from_email or settings.EMAIL_FROM_EMAIL,
                "name": from_name or settings.EMAIL_FROM_NAME,
            },
            "to": [{"email": to_email}],
            "subject": subject,
            "htmlContent": html_content,
        }
        try:
            response = await client.post("/v3/smtp/email", data=payload)
            return 200 <= response.status_code < 300
        except Exception:
            return False