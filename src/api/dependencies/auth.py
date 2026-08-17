from typing import Dict, List, Optional, Union

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.security.jwt import decode_access_token

security = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Dict:
    token = None
    if credentials is not None:
        token = credentials.credentials
    if not token:
        cookie_header = request.headers.get("cookie") or ""
        for part in cookie_header.split(";"):
            part = part.strip()
            if part.startswith("token="):
                token = part[len("token="):]
                break
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No authentication token provided",
        )
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    request.state.user = payload
    return payload


def auth_middleware(required_roles: Optional[Union[str, List[str]]] = None):
    roles: List[str] = []
    if isinstance(required_roles, str):
        roles = [required_roles]
    elif isinstance(required_roles, list):
        roles = required_roles

    async def dependency(user: Dict = Depends(get_current_user)) -> Dict:
        if roles and user.get("role") not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden: Insufficient permissions",
            )
        return user

    return dependency