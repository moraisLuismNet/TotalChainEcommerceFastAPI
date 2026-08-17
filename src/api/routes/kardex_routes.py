from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import kardex_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db

router = APIRouter(prefix="/kardex", tags=["Kardex"])


@router.get("")
async def get_all(db: AsyncSession = Depends(get_db)):
    return await kardex_controller.get_all(db)


@router.get("/product/{product_code}")
async def get_by_product_code(product_code: str, db: AsyncSession = Depends(get_db)):
    return await kardex_controller.get_by_product_code(product_code, db)


@router.post("/entry")
async def register_entry(
    payload: kardex_controller.KardexMovementBody,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await kardex_controller.register_entry(payload, db)


@router.post("/exit")
async def register_exit(
    payload: kardex_controller.KardexMovementBody,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await kardex_controller.register_exit(payload, db)