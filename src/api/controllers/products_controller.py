from typing import Any, Optional

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.catalog_schemas import ProductBase, ProductUpdate
from src.domain.schemas.mappers import product_dto
from src.services.product_service import ProductService


class StockUpdateBody(BaseModel):
    quantity: int


async def get_all(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        products = await ProductService(db).get_all()
        return ResponseHelper.success(
            [product_dto(product) for product in products],
            "Products retrieved successfully",
        )
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve products", error, 500)


async def get_by_id(product_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        product = await ProductService(db).get_by_id(product_id)
        if product is None:
            return ResponseHelper.error("Product not found", None, 404)
        return ResponseHelper.success(product_dto(product), "Product retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def get_by_reference_id(reference_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        products = await ProductService(db).get_by_reference_id(reference_id)
        return ResponseHelper.success(
            [product_dto(product) for product in products],
            "Products by reference",
        )
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve products", error, 500)


async def search_by_name(text: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        products = await ProductService(db).search_by_name(text)
        return ResponseHelper.success(
            [product_dto(product) for product in products],
            "Search results",
        )
    except Exception as error:
        return ResponseHelper.error("Search failed", error, 500)


async def search_by_code(code: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        products = await ProductService(db).search_by_code(code)
        return ResponseHelper.success(
            [product_dto(product) for product in products],
            "Search results",
        )
    except Exception as error:
        return ResponseHelper.error("Search failed", error, 500)


async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        products = await ProductService(db).get_sorted(ascending)
        return ResponseHelper.success(
            [product_dto(product) for product in products],
            "Sorted products",
        )
    except Exception as error:
        return ResponseHelper.error("Sort failed", error, 500)


async def create(
    payload: ProductBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        data = payload.model_dump(exclude_none=True)
        data["UnitPrice"] = payload.unit_price()
        product = await ProductService(db).create(data, user.get("email") or "system")
        return ResponseHelper.success(product_dto(product), "Product created successfully", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create product", error, 400)


async def update(
    product_id: str,
    payload: ProductUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        product = await ProductService(db).update(product_id, payload.model_dump(exclude_none=True), user.get("email") or "system")
        if product is None:
            return ResponseHelper.error("Product not found", None, 404)
        return ResponseHelper.success(product_dto(product), "Product updated successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to update product", error, 400)


async def remove(
    product_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        deleted = await ProductService(db).delete(product_id, user.get("email") or "system")
        if not deleted:
            return ResponseHelper.error("Product not found", None, 404)
        return ResponseHelper.no_content()
    except Exception as error:
        return ResponseHelper.error("Failed to delete product", error, 500)


async def update_stock(
    product_id: str,
    payload: Optional[StockUpdateBody] = None,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        quantity = payload.quantity if payload is not None else None
        if quantity is None:
            return ResponseHelper.error("quantity is required", None, 400)
        result = await ProductService(db).update_stock(product_id, quantity)
        return ResponseHelper.success(
            {"newStock": result["newStock"]},
            f"Stock updated by {quantity} units",
        )
    except ValueError as error:
        message = str(error)
        if "not found" in message:
            return ResponseHelper.error(message, None, 404)
        return ResponseHelper.error("Failed to update stock", error, 400)
    except Exception as error:
        return ResponseHelper.error("Failed to update stock", error, 400)