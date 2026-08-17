from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import products_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.catalog_schemas import ProductBase, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("")
async def get_all(db: AsyncSession = Depends(get_db)):
    return await products_controller.get_all(db)


@router.post("")
async def create(
    payload: ProductBase,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await products_controller.create(payload, user, db)


@router.get("/by-reference/{reference_id}")
async def get_by_reference_id(reference_id: str, db: AsyncSession = Depends(get_db)):
    return await products_controller.get_by_reference_id(reference_id, db)


@router.get("/search/name/{text}", include_in_schema=False)
async def search_by_name(text: str, db: AsyncSession = Depends(get_db)):
    return await products_controller.search_by_name(text, db)


@router.get("/search/code/{code}", include_in_schema=False)
async def search_by_code(code: str, db: AsyncSession = Depends(get_db)):
    return await products_controller.search_by_code(code, db)


@router.get("/sorted", include_in_schema=False)
async def get_sorted(
    ascending: bool = True,
    db: AsyncSession = Depends(get_db),
):
    return await products_controller.get_sorted(ascending, db)


@router.get("/{product_id}")
async def get_by_id(product_id: str, db: AsyncSession = Depends(get_db)):
    return await products_controller.get_by_id(product_id, db)


@router.put("/{product_id}")
async def update(
    product_id: str,
    payload: ProductUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await products_controller.update(product_id, payload, user, db)


@router.delete("/{product_id}")
async def remove(
    product_id: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await products_controller.remove(product_id, user, db)


@router.patch("/{product_id}/stock")
async def update_stock(
    product_id: str,
    payload: products_controller.StockUpdateBody,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await products_controller.update_stock(product_id, payload, user, db)