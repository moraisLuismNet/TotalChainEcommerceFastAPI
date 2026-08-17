import json
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security.jwt import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    get_salt,
    verify_password,
)
from src.domain.repositories.cart_repository import CartRepository
from src.domain.repositories.user_repository import UserRepository
from src.domain.schemas.mappers import user_dto
from src.services.audit_log_service import AuditLogService
from src.services.cart_service import CartService


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = UserRepository(db)
        self.audit_service = AuditLogService(db)

    async def register(self, data: dict) -> dict:
        email = (data.get("Email") or "").strip().lower()
        if not email:
            raise ValueError("Email is required")
        if await self.repository.email_exists(email):
            raise ValueError("Email already in use")

        salt = get_salt(10)
        hashed_password = get_password_hash(data.get("Password") or "", 10, salt.encode("utf-8"))
        user = await self.repository.create(
            {
                "Email": email,
                "Name": data.get("Name") or email,
                "Password": hashed_password,
                "Role": "User",
                "Salt": salt,
                "Address": data.get("Address"),
                "PhoneNumber": data.get("PhoneNumber"),
                "CartId": None,
            }
        )
        await self.db.flush()

        try:
            cart = await CartService(self.db).create_cart(email, enabled=True)
            user.CartId = cart.IdCart
            await self.db.flush()
        except Exception:
            pass

        await self.audit_service.add("User", user.Email, "Added", None, json.dumps(user_dto(user)), "system")
        return user

    async def login(self, data: dict) -> Optional[dict]:
        email = (data.get("Email") or "").strip().lower()
        password = data.get("Password") or ""
        user = await self.repository.get_by_email(email)
        if user is None or not verify_password(password, user.Password):
            return None
        from src.services.token_service import TokenService

        return TokenService().generate_token(user)

    async def get_all(self):
        users = await self.repository.get_all()
        return [
            {**user_dto(user), "hasActiveCart": await CartService(self.db).has_active_cart(user.Email)}
            for user in users
        ]

    async def get_by_email(self, email: str):
        return await self.repository.get_by_email(email)

    async def update(self, email: str, data: dict, changed_by: str = "system"):
        user = await self.repository.get_by_email(email)
        if user is None:
            return None
        old_values = json.dumps(user_dto(user))
        updates = {}
        if data.get("Name") is not None:
            updates["Name"] = data["Name"]
        if data.get("Address") is not None:
            updates["Address"] = data["Address"]
        if data.get("PhoneNumber") is not None:
            updates["PhoneNumber"] = data["PhoneNumber"]
        await self.repository.update(email, updates)
        await self.audit_service.add("User", email, "Modified", old_values, json.dumps(user_dto(user)), changed_by)
        return user

    async def delete(self, email: str, changed_by: str = "system"):
        user = await self.repository.get_by_email(email)
        if user is None:
            return False
        old_values = json.dumps(user_dto(user))
        await self.repository.delete(email)
        await self.audit_service.add("User", email, "Deleted", old_values, None, changed_by)
        return True

    async def change_password(self, email: str, data: dict):
        user = await self.repository.get_by_email(email)
        if user is None:
            raise ValueError("User not found")
        if not verify_password(data.get("CurrentPassword", ""), user.Password):
            raise ValueError("Current password is incorrect")
        salt = get_salt(10)
        hashed_password = get_password_hash(data.get("NewPassword", ""), 10, salt.encode("utf-8"))
        await self.repository.update(email, {"Password": hashed_password, "Salt": salt})
        return user

    async def generate_reset_token(self, email: str) -> Optional[str]:
        user = await self.repository.get_by_email(email)
        if user is None:
            return None
        return create_access_token({"email": user.Email, "purpose": "reset"})

    async def confirm_account(self, token: str) -> Optional[dict]:
        payload = decode_access_token(token)
        if payload is None:
            return None
        email = payload.get("email")
        if not email:
            return None
        user = await self.repository.get_by_email(email)
        if user is None:
            return None
        new_token = create_access_token({"email": email, "role": user.Role})
        return {"email": email, "user": user_dto(user), "Token": new_token}

    async def reset_password_with_token(
        self, token: str, new_password: str, confirm_password: Optional[str] = None
    ) -> Optional[dict]:
        payload = decode_access_token(token)
        if payload is None or payload.get("purpose") != "reset":
            return None
        email = payload.get("email")
        if not email:
            return None
        if confirm_password is not None and confirm_password != new_password:
            raise ValueError("Passwords do not match")
        user = await self.repository.get_by_email(email)
        if user is None:
            return None
        salt = get_salt(10)
        hashed_password = get_password_hash(new_password, 10, salt.encode("utf-8"))
        await self.repository.update(email, {"Password": hashed_password, "Salt": salt})
        new_token = create_access_token({"email": email, "role": user.Role})
        return {"email": email, "Token": new_token}