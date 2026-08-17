from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    Email: EmailStr
    Name: str
    Password: str
    Address: Optional[str] = None
    PhoneNumber: Optional[str] = None


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    email: str
    password: str

    def normalized_email(self) -> str:
        return (self.email or "").strip().lower()

    def normalized_password(self) -> str:
        return self.password or ""


class UserUpdate(BaseModel):
    Name: Optional[str] = None
    Address: Optional[str] = None
    PhoneNumber: Optional[str] = None


class TokenResponse(BaseModel):
    Token: str
    User: dict
    Expiration: str