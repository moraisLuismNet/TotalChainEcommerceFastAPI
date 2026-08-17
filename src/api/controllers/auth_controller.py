from typing import Any

from fastapi import Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config.database import get_db
from src.core.config.settings import settings
from src.core.helpers.response_helper import ResponseHelper
from src.core.security.jwt import create_access_token
from src.domain.schemas.mappers import user_dto
from src.services.user_service import UserService


class RegisterBody(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)
    Email: str = Field(alias="email")
    Name: str = ""
    Password: str = Field(alias="password")
    Address: str | None = None
    PhoneNumber: str | None = None


def _set_token_cookie(response, token: str, same_site: str = "lax") -> None:
    response.set_cookie(
        key="token",
        value=token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite=same_site,
        max_age=86400000,
    )


async def register(
    payload: RegisterBody,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        user = await UserService(db).register(payload.model_dump())
        register_token = create_access_token({"email": user.Email, "role": user.Role})
        response = ResponseHelper.success(
            data={"user": user_dto(user), "token": register_token},
            message="User registered successfully",
            status=201,
        )
        _set_token_cookie(response, register_token, same_site="strict")
        return response
    except Exception as error:
        return ResponseHelper.error("Error registering user", error, 400)


async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        data = {"Email": payload.normalized_email(), "Password": payload.normalized_password()}
        result = await UserService(db).login(data)
        if result is None:
            return ResponseHelper.error("Invalid email or password", None, 401)
        response = ResponseHelper.success(
            data={
                "Token": result["Token"],
                "User": result["User"],
                "Expiration": result["Expiration"],
            },
            message="Login successful",
        )
        _set_token_cookie(response, result["Token"], same_site="lax")
        return response
    except Exception as error:
        return ResponseHelper.error("Error during login", error, 500)