from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import references_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.catalog_schemas import ReferenceBase

router = APIRouter(prefix="/references", tags=["References"])


@router.get("")
async def get_all(db: AsyncSession = Depends(get_db)):
    return await references_controller.get_all(db)


@router.post("")
async def create(
    payload: ReferenceBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await references_controller.create(payload, user, db)


@router.get("/by-subcategory/{sub_category_id}")
async def get_by_sub_category_id(sub_category_id: str, db: AsyncSession = Depends(get_db)):
    return await references_controller.get_by_sub_category_id(sub_category_id, db)


@router.get("/search/{text}", include_in_schema=False)
async def search_by_name(text: str, db: AsyncSession = Depends(get_db)):
    return await references_controller.search_by_name(text, db)


@router.get("/sorted", include_in_schema=False)
async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
):
    return await references_controller.get_sorted(ascending, db)


@router.get("/{reference_id}")
async def get_by_id(reference_id: str, db: AsyncSession = Depends(get_db)):
    return await references_controller.get_by_id(reference_id, db)


@router.put("/{reference_id}")
async def update(
    reference_id: str,
    payload: ReferenceBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await references_controller.update(reference_id, payload, user, db)


@router.delete("/{reference_id}")
async def remove(
    reference_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await references_controller.remove(reference_id, user, db)