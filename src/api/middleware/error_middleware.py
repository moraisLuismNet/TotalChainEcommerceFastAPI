import json
from datetime import datetime, timezone
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse, StreamingResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import Response

ENVELOPE_KEYS = {"message", "code", "timestamp"}


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class SuccessResponseMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Response:
        response = await call_next(request)
        if response.status_code < 200 or response.status_code >= 300:
            return response
        if isinstance(response, StreamingResponse):
            return response
        if not isinstance(response, JSONResponse):
            return response
        try:
            body = json.loads(response.body.decode("utf-8"))
        except (ValueError, AttributeError, UnicodeDecodeError):
            return response
        if isinstance(body, dict) and ENVELOPE_KEYS.issubset(set(body.keys())):
            return response
        return JSONResponse(
            status_code=response.status_code,
            content={
                "message": "Success",
                "code": response.status_code,
                "timestamp": _timestamp(),
                "data": body,
            },
        )


class CommonErrorMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Response:
        try:
            response = await call_next(request)
        except StarletteHTTPException as error:
            return JSONResponse(
                status_code=error.status_code,
                content={
                    "message": str(error.detail),
                    "statusCode": error.status_code,
                    "timestamp": _timestamp(),
                },
            )
        except Exception as error:  # pragma: no cover
            return JSONResponse(
                status_code=500,
                content={
                    "message": "Internal Server Error",
                    "statusCode": 500,
                    "timestamp": _timestamp(),
                    "error": str(error),
                },
            )
        if response.status_code >= 400:
            try:
                body = json.loads(response.body.decode("utf-8"))
            except (ValueError, AttributeError, UnicodeDecodeError):
                return response
            if isinstance(body, dict) and "message" in body and "statusCode" in body:
                return response
        return response


SUCCESS_MIDDLEWARE = SuccessResponseMiddleware
COMMON_ERROR_MIDDLEWARE = CommonErrorMiddleware