from typing import Any

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import kardex_dto
from src.services.kardex_service import KardexService


class KardexMovementBody(BaseModel):
    ProductId: str
    Quantity: int


async def get_all(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        records = await KardexService(db).get_all()
        return ResponseHelper.success(records, "Kardex entries retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve kardex entries", error, 500)


async def get_by_product_code(product_code: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        records = await KardexService(db).get_by_product_id(product_code)
        return ResponseHelper.success(records, "Kardex entries by product")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve kardex entries", error, 500)


async def register_entry(payload: KardexMovementBody, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        entry = await KardexService(db).register_entry(payload.ProductId, payload.Quantity)
        return ResponseHelper.success(kardex_dto(entry), "Entry registered", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to register entry", error, 400)


async def register_exit(payload: KardexMovementBody, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        exit_record = await KardexService(db).register_exit(payload.ProductId, payload.Quantity)
        return ResponseHelper.success(kardex_dto(exit_record), "Exit registered", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to register exit", error, 400)