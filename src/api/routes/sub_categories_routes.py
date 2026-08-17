from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import sub_categories_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.catalog_schemas import SubCategoryCreate, SubCategoryUpdate

router = APIRouter(prefix="/subcategories", tags=["Subcategories"])


@router.get("")
async def get_all(db: AsyncSession = Depends(get_db)):
    return await sub_categories_controller.get_all(db)


@router.get("/by-category/{category_id}")
async def get_by_category_id(category_id: str, db: AsyncSession = Depends(get_db)):
    return await sub_categories_controller.get_by_category_id(category_id, db)


@router.get("/search/{text}", include_in_schema=False)
async def search_by_name(text: str, db: AsyncSession = Depends(get_db)):
    return await sub_categories_controller.search_by_name(text, db)


@router.get("/sorted", include_in_schema=False)
async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
):
    return await sub_categories_controller.get_sorted(ascending, db)


@router.get("/{sub_category_id}")
async def get_by_id(sub_category_id: str, db: AsyncSession = Depends(get_db)):
    return await sub_categories_controller.get_by_id(sub_category_id, db)


@router.post("")
async def create(
    payload: SubCategoryCreate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await sub_categories_controller.create(payload, user, db)


@router.put("/{sub_category_id}")
async def update(
    sub_category_id: str,
    payload: SubCategoryUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await sub_categories_controller.update(sub_category_id, payload, user, db)


@router.delete("/{sub_category_id}")
async def remove(
    sub_category_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await sub_categories_controller.remove(sub_category_id, user, db)