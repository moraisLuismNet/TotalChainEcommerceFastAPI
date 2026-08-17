from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.catalog_schemas import ReferenceBase
from src.domain.schemas.mappers import reference_dto
from src.services.reference_service import ReferenceService, reference_payload


async def get_all(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await ReferenceService(db).get_all()
        return ResponseHelper.success(
            [reference_dto(item, item.ProductCount) for item in items],
            "References retrieved successfully",
        )
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve references", error, 500)


async def create(
    payload: ReferenceBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        item = await ReferenceService(db).create(payload.model_dump(exclude_none=True), user.get("email") or "system")
        return ResponseHelper.success(reference_payload(item), "Reference created", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create reference", error, 400)


async def get_by_sub_category_id(sub_category_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await ReferenceService(db).get_by_sub_category_id(sub_category_id)
        return ResponseHelper.success(
            [reference_dto(item, item.ProductCount) for item in items],
            "References by subcategory",
        )
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve references", error, 500)


async def search_by_name(text: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await ReferenceService(db).search_by_name(text)
        return ResponseHelper.success([reference_dto(item) for item in items], "Search results")
    except Exception as error:
        return ResponseHelper.error("Search failed", error, 500)


async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        items = await ReferenceService(db).get_sorted(ascending)
        return ResponseHelper.success([reference_dto(item) for item in items], "Sorted references")
    except Exception as error:
        return ResponseHelper.error("Sort failed", error, 500)


async def get_by_id(reference_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        item = await ReferenceService(db).get_by_id(reference_id)
        if item is None:
            return ResponseHelper.error("Reference not found", None, 404)
        count = await ReferenceService(db).repository.get_product_count(reference_id)
        return ResponseHelper.success(reference_dto(item, count), "Reference retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def update(
    reference_id: str,
    payload: ReferenceBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        item = await ReferenceService(db).update(reference_id, payload.model_dump(exclude_none=True), user.get("email") or "system")
        if item is None:
            return ResponseHelper.error("Reference not found", None, 404)
        return ResponseHelper.success(reference_payload(item), "Reference updated")
    except Exception as error:
        return ResponseHelper.error("Failed to update reference", error, 500)


async def remove(
    reference_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        deleted = await ReferenceService(db).delete(reference_id, user.get("email") or "system")
        if not deleted:
            return ResponseHelper.error("Reference not found", None, 404)
        return ResponseHelper.no_content()
    except Exception as error:
        return ResponseHelper.error("Failed to delete reference", error, 500)