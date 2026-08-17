from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.catalog_schemas import CategoryBase
from src.domain.schemas.mappers import category_dto
from src.services.category_service import CategoryService


async def get_all(db: AsyncSession = Depends(get_db)) -> Any:
    try:
        categories = await CategoryService(db).get_all()
        return ResponseHelper.success(categories, "Categories retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve categories", error, 500)


async def create(
    payload: CategoryBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        category = await CategoryService(db).create(payload.model_dump(exclude_none=True), user.get("email") or "system")
        return ResponseHelper.success(category_dto(category), "Category created successfully", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create category", error, 400)


async def search_by_name(text: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        items = await CategoryService(db).search_by_name(text)
        return ResponseHelper.success([category_dto(item) for item in items], "Search results")
    except Exception as error:
        return ResponseHelper.error("Search failed", error, 500)


async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        items = await CategoryService(db).get_sorted(ascending)
        return ResponseHelper.success([category_dto(item) for item in items], "Sorted categories")
    except Exception as error:
        return ResponseHelper.error("Sort failed", error, 500)


async def get_by_id(category_id: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        category = await CategoryService(db).get_by_id(category_id)
        if category is None:
            return ResponseHelper.error("Category not found", None, 404)
        count = await CategoryService(db).repository.get_subcategory_count(category_id)
        return ResponseHelper.success(category_dto(category, count), "Category retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def update(
    category_id: str,
    payload: CategoryBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        category = await CategoryService(db).update(category_id, payload.model_dump(exclude_none=True), user.get("email") or "system")
        if category is None:
            return ResponseHelper.error("Category not found", None, 404)
        return ResponseHelper.success(category_dto(category), "Category updated successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to update category", error, 500)


async def remove(
    category_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        deleted = await CategoryService(db).delete(category_id, user.get("email") or "system")
        if not deleted:
            return ResponseHelper.error("Category not found", None, 404)
        return ResponseHelper.no_content()
    except Exception as error:
        return ResponseHelper.error("Failed to delete category", error, 500)