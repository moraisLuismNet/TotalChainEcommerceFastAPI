from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from src.core.security.jwt import create_access_token, decode_access_token, validate_token


class TokenService:
    def generate_token(self, user: Any) -> Dict[str, Any]:
        payload = {
            "sub": user.Email,
            "email": user.Email,
            "role": user.Role,
            "cartId": user.CartId or 0,
        }
        expires_delta = timedelta(days=1)
        token = create_access_token(payload, expires_delta=expires_delta)
        return {
            "Token": token,
            "User": {
                "Email": user.Email,
                "Name": user.Name,
                "Role": user.Role,
                "CartId": user.CartId,
            },
            "Expiration": (datetime.utcnow() + expires_delta).isoformat(),
        }

    def validate_token(self, token: str) -> bool:
        return validate_token(token)

    def get_user_email_from_token(self, token: str) -> Optional[str]:
        payload = decode_access_token(token)
        if payload is None:
            return None
        return payload.get("email") or payload.get("sub")