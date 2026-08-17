from typing import Optional, Tuple

from src.core.security.jwt import get_password_hash, get_salt, verify_password


class HashService:
    def hash(self, plain_text: str, salt: Optional[str] = None) -> Tuple[str, str]:
        if salt is None:
            salt = get_salt(10)
        hashed = get_password_hash(plain_text, rounds=10, salt=salt.encode("utf-8"))
        return hashed, salt

    def verify(self, plain_text: str, hashed_password: str) -> bool:
        return verify_password(plain_text, hashed_password)