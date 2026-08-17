from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import stocks_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db

router = APIRouter(prefix="/stocks", tags=["Stocks"])


@router.get("")
async def get_all(db: AsyncSession = Depends(get_db)):
    return await stocks_controller.get_all(db)


@router.post("")
async def create(
    payload: stocks_controller.StockCreateBody,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await stocks_controller.create(payload, db)


@router.get("/product/{product_id}")
async def get_by_product(product_id: str, db: AsyncSession = Depends(get_db)):
    return await stocks_controller.get_by_product(product_id, db)


@router.put("/{stock_id}")
async def update(
    stock_id: str,
    payload: stocks_controller.StockUpdateBody,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await stocks_controller.update(stock_id, payload, db)


@router.delete("/{stock_id}")
async def remove(
    stock_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await stocks_controller.remove(stock_id, db)