from typing import Any, Dict, Optional

from src.clients.http_client import ExternalServiceClient
from src.core.config.settings import settings

STRIPE_API_URL = "https://api.stripe.com/v1"


class StripeClient:
    def __init__(self):
        self.secret_key = settings.STRIPE_SECRET_KEY
        self.publishable_key = settings.STRIPE_PUBLISHABLE_KEY

    def _client(self) -> ExternalServiceClient:
        return ExternalServiceClient(
            STRIPE_API_URL,
            headers={"Authorization": f"Bearer {self.secret_key}"},
            timeout=60.0,
        )

    def _expand(self, payload: Dict[str, Any], dotted: str, value: Any) -> None:
        parts = dotted.split(".")
        current = payload
        for part in parts[:-1]:
            current = current.setdefault(part, {})
        current[parts[-1]] = value

    async def create_checkout_session(self, request: Dict[str, Any]) -> Dict[str, Any]:
        amount = request.get("Amount")
        if amount is None or not isinstance(amount, (int, float)) or float(amount) <= 0:
            raise ValueError("Amount must be a valid number greater than 0")
        unit_amount = int(round(float(amount) * 100))
        currency = request.get("Currency") or "eur"
        user_email = request.get("UserEmail") or request.get("email")

        payload: Dict[str, Any] = {
            "mode": "payment",
            "locale": "es",
            "payment_method_types": ["card"],
            "success_url": f"{settings.STRIPE_SUCCESS_URL}?session_id={{CHECKOUT_SESSION_ID}}",
            "cancel_url": settings.STRIPE_CANCEL_URL,
            "metadata": {"user_email": user_email or ""},
            "line_items": [
                {
                    "price_data": {
                        "currency": currency,
                        "unit_amount": unit_amount,
                        "product_data": {"name": "Payment for your order"},
                    },
                    "quantity": 1,
                }
            ],
        }

        response = await self._client().post("/checkout/sessions", data=payload, form=True)
        if response.status_code >= 400:
            raise ValueError(f"Stripe error: {response.text[:500]}")
        body = response.json()
        return {
            "SessionId": body.get("id"),
            "SessionUrl": body.get("url") or "",
            "PublishableKey": self.publishable_key,
        }

    async def retrieve_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        response = await self._client().get(f"/checkout/sessions/{session_id}")
        if response.status_code >= 400:
            return None
        try:
            return response.json()
        except Exception:
            return None