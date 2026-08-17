from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import carts_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.operation_schemas import CartItem, CartItemUpdate

router = APIRouter(prefix="/carts", tags=["Carts"])


@router.get("")
async def get_all_carts(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.get_all_carts(user, db)


@router.get("/status/{email}")
async def get_cart_status(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.get_cart_status(email, db)


@router.get("/{email}")
async def get_cart_by_email(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.get_cart_by_email(email, db)


@router.get("/{email}/details")
async def get_cart_details(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.get_cart_details(email, db)


@router.get("/{email}/count")
async def get_cart_count(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.get_cart_count(email, db)


@router.post("/{email}/items")
async def add_item(
    email: str,
    payload: CartItem,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.add_item(email, payload, db)


@router.put("/{email}/items")
async def update_item(
    email: str,
    payload: CartItemUpdate,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.update_item(email, payload, db)


@router.delete("/{email}/clear", include_in_schema=False)
async def clear_cart(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.clear_cart(email, db)


@router.delete("/{email}/items/{product_id}")
async def remove_item(
    email: str,
    product_id: str,
    amount: int = 1,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.remove_item(email, product_id, amount, db)


@router.patch("/{email}/disable")
async def disable_cart(
    email: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.disable_cart(email, user, db)


@router.patch("/{email}/enable")
async def enable_cart(
    email: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await carts_controller.enable_cart(email, user, db)