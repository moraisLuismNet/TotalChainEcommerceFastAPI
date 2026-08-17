from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.catalog_schemas import SubCategoryBase
from src.domain.schemas.mappers import sub_category_dto
from src.services.sub_category_service import SubCategoryService, sub_payload


async def get_all(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await SubCategoryService(db).get_all()
        return ResponseHelper.success(
            [sub_category_dto(item, item.ReferenceCount) for item in items],
            "Subcategories retrieved successfully",
        )
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve subcategories", error, 500)


async def create(
    payload: SubCategoryBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        item = await SubCategoryService(db).create(payload.model_dump(exclude_none=True), user.get("email") or "system")
        return ResponseHelper.success(sub_payload(item), "Subcategory created", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create subcategory", error, 400)


async def get_by_category_id(category_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await SubCategoryService(db).get_by_category_id(category_id)
        return ResponseHelper.success(
            [sub_category_dto(item, item.ReferenceCount) for item in items],
            "Subcategories by category",
        )
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve subcategories", error, 500)


async def search_by_name(text: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await SubCategoryService(db).search_by_name(text)
        return ResponseHelper.success([sub_category_dto(item) for item in items], "Search results")
    except Exception as error:
        return ResponseHelper.error("Search failed", error, 500)


async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        items = await SubCategoryService(db).get_sorted(ascending)
        return ResponseHelper.success([sub_category_dto(item) for item in items], "Sorted subcategories")
    except Exception as error:
        return ResponseHelper.error("Sort failed", error, 500)


async def get_by_id(sub_category_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        item = await SubCategoryService(db).get_by_id(sub_category_id)
        if item is None:
            return ResponseHelper.error("Subcategory not found", None, 404)
        count = await SubCategoryService(db).repository.get_reference_count(sub_category_id)
        return ResponseHelper.success(sub_category_dto(item, count), "Subcategory retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def update(
    sub_category_id: str,
    payload: SubCategoryBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        item = await SubCategoryService(db).update(sub_category_id, payload.model_dump(exclude_none=True), user.get("email") or "system")
        if item is None:
            return ResponseHelper.error("Subcategory not found", None, 404)
        return ResponseHelper.success(sub_payload(item), "Subcategory updated")
    except Exception as error:
        return ResponseHelper.error("Failed to update subcategory", error, 500)


async def remove(
    sub_category_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        deleted = await SubCategoryService(db).delete(sub_category_id, user.get("email") or "system")
        if not deleted:
            return ResponseHelper.error("Subcategory not found", None, 404)
        return ResponseHelper.no_content()
    except Exception as error:
        return ResponseHelper.error("Failed to delete subcategory", error, 500)