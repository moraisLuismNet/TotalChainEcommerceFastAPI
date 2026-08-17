from typing import Any, Optional

from fastapi import Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import stock_dto
from src.services.stock_service import StockService


class StockCreateBody(BaseModel):
    model_config = ConfigDict(extra="ignore")

    Id: Optional[str] = None
    ProductId: str
    Quantity: int
    Unit: Optional[str] = None


class StockUpdateBody(BaseModel):
    model_config = ConfigDict(extra="ignore")

    Quantity: Optional[int] = None
    Unit: Optional[str] = None
    Warehouse: Optional[str] = None


async def get_all(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        stocks = await StockService(db).get_all()
        return ResponseHelper.success(stocks, "Stocks retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve stocks", error, 500)


async def get_by_product(product_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        stocks = await StockService(db).get_by_product_id(product_id)
        return ResponseHelper.success(stocks, "Stocks by product")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve stocks", error, 500)


async def create(payload: StockCreateBody, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        stock = await StockService(db).create(payload.model_dump(exclude_none=True))
        return ResponseHelper.success(stock_dto(stock), "Stock created", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create stock", error, 400)


async def update(stock_id: str, payload: StockUpdateBody, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        stock = await StockService(db).update(stock_id, payload.model_dump(exclude_none=True))
        if stock is None:
            return ResponseHelper.error("Stock not found", None, 404)
        return ResponseHelper.success(stock_dto(stock), "Stock updated")
    except Exception as error:
        return ResponseHelper.error("Failed to update stock", error, 500)


async def remove(stock_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        success = await StockService(db).delete(stock_id)
        if not success:
            return ResponseHelper.error("Stock not found", None, 404)
        return ResponseHelper.no_content()
    except Exception as error:
        return ResponseHelper.error("Failed to delete stock", error, 500)