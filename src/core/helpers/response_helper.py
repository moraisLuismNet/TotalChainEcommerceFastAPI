from datetime import datetime, timezone
from typing import Any

from fastapi.responses import JSONResponse

SUCCESS_MESSAGES: dict[int, str] = {
    200: "Success",
    201: "Created",
}
ERROR_MESSAGES: dict[int, str] = {
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    500: "Internal Server Error",
}


class ResponseHelper:
    @staticmethod
    def success(data: Any = None, message: str = "Success", status: int = 200) -> JSONResponse:
        payload = {
            "message": message or SUCCESS_MESSAGES.get(status, "Success"),
            "code": status,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        if data is not None:
            payload["data"] = data
        return JSONResponse(status_code=status, content=payload)

    @staticmethod
    def error(message: str, error: Any = None, status: int = 500) -> JSONResponse:
        payload: dict[str, Any] = {
            "message": message or ERROR_MESSAGES.get(status, "Error"),
            "code": status,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        if error is not None:
            payload["error"] = str(error)
        return JSONResponse(status_code=status, content=payload)

    @staticmethod
    def no_content() -> JSONResponse:
        return JSONResponse(status_code=204, content=None)