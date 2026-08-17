from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import categories_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.catalog_schemas import CategoryBase

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("")
async def get_all(db: AsyncSession = Depends(get_db)):
    return await categories_controller.get_all(db)


@router.post("")
async def create(
    payload: CategoryBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await categories_controller.create(payload, user, db)


@router.get("/search/{text}", include_in_schema=False)
async def search_by_name(text: str, db: AsyncSession = Depends(get_db)):
    return await categories_controller.search_by_name(text, db)


@router.get("/sorted", include_in_schema=False)
async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
):
    return await categories_controller.get_sorted(ascending, db)


@router.get("/{category_id}", include_in_schema=False)
async def get_by_id(category_id: str, db: AsyncSession = Depends(get_db)):
    return await categories_controller.get_by_id(category_id, db)


@router.put("/{category_id}")
async def update(
    category_id: str,
    payload: CategoryBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await categories_controller.update(category_id, payload, user, db)


@router.delete("/{category_id}")
async def remove(
    category_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await categories_controller.remove(category_id, user, db)