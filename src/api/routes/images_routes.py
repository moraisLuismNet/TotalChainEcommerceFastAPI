from fastapi import APIRouter, Query

from src.api.controllers import images_controller

router = APIRouter(prefix="/images", tags=["Images"])


@router.get("/proxy", include_in_schema=False)
async def proxy(url: str = Query(default="")):
    return await images_controller.proxy(url)