from typing import Any, Optional

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import cart_dto
from src.domain.schemas.operation_schemas import CartItem, CartItemUpdate
from src.services.cart_service import CartService


async def get_all_carts(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        carts = await CartService(db).get_all_carts()
        return ResponseHelper.success([cart_dto(cart) for cart in carts], "Carts retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve carts", error, 500)


async def get_cart_status(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        status = await CartService(db).get_cart_status(email)
        if status is None:
            return ResponseHelper.error("Cart not found", None, 404)
        return ResponseHelper.success(status, "Cart status retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve cart status", error, 500)


async def get_cart_by_email(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        cart = await CartService(db).get_cart_by_email(email)
        if cart is None:
            return ResponseHelper.error("Cart not found", None, 404)
        return ResponseHelper.success(cart_dto(cart), "Cart retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve cart", error, 500)


async def get_cart_details(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        cart = await CartService(db).get_cart_by_email(email)
        if cart is None:
            return ResponseHelper.error("Cart not found", None, 404)
        return ResponseHelper.success(cart_dto(cart), "Cart details retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve cart details", error, 500)


async def get_cart_count(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        count = await CartService(db).get_cart_count(email)
        return ResponseHelper.success({"count": count}, "Cart count retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve cart count", error, 500)


async def add_item(
    email: str,
    payload: CartItem,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        cart = await CartService(db).add_item_to_cart(email, payload.model_dump(exclude_none=True))
        return ResponseHelper.success(cart_dto(cart) if cart else None, "Item added to cart")
    except Exception as error:
        return ResponseHelper.error("Failed to add item to cart", error, 400)


async def update_item(
    email: str,
    payload: CartItemUpdate,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        cart = await CartService(db).update_item_in_cart(email, payload.model_dump())
        return ResponseHelper.success(cart_dto(cart) if cart else None, "Item updated in cart")
    except Exception as error:
        return ResponseHelper.error("Failed to update item in cart", error, 400)


async def remove_item(
    email: str,
    product_id: str,
    amount: int = 1,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        cart = await CartService(db).remove_item_from_cart(email, product_id, amount)
        return ResponseHelper.success(cart_dto(cart) if cart else None, "Item removed from cart")
    except Exception as error:
        return ResponseHelper.error("Failed to remove item from cart", error, 400)


async def clear_cart(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        await CartService(db).clear_cart(email)
        return ResponseHelper.success(None, "Cart cleared")
    except Exception as error:
        return ResponseHelper.error("Failed to clear cart", error, 400)


async def disable_cart(
    email: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        cart_id = await CartService(db).disable_cart(email)
        if cart_id is None:
            return ResponseHelper.error("Cart not found", None, 404)
        return ResponseHelper.success({"cartId": cart_id}, "Cart disabled successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to disable cart", error, 500)


async def enable_cart(
    email: str,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        cart = await CartService(db).enable_cart(email)
        return ResponseHelper.success(cart_dto(cart) if cart else None, "Cart enabled successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to enable cart", error, 500)