from typing import Any, Optional
from urllib.parse import urlparse

import httpx
from fastapi import Depends
from fastapi.responses import JSONResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config.database import get_db

REDIRECT_LIMIT = 5


async def proxy(url: str, db: AsyncSession = Depends(get_db)) -> Any:
    if not url or not url.strip():
        return JSONResponse(status_code=400, content={"error": "Missing url query parameter"})
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("Invalid URL")
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid URL"})
    try:
        async with httpx.AsyncClient(follow_redirects=True, max_redirects=REDIRECT_LIMIT, timeout=30) as client:
            response = await client.get(url)
        if response.status_code >= 400:
            return Response(status_code=response.status_code)
        return Response(
            content=response.content,
            media_type=response.headers.get("content-type") or "image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )
    except Exception:
        return JSONResponse(status_code=502, content={"error": "Failed to fetch image"})