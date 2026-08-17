from typing import Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import cart_dto, cart_detail_dto
from src.domain.schemas.operation_schemas import CartItem
from src.services.cart_service import CartService


async def get_cart_details(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        cart = await CartService(db).get_active_cart_by_email(email)
        if cart is None:
            return ResponseHelper.success([], "Cart details retrieved")
        details = getattr(cart, "CartDetails", None) or []
        return ResponseHelper.success([cart_detail_dto(detail) for detail in details], "Cart details retrieved")
    except Exception as error:
        return ResponseHelper.error("Failed to get cart details", error, 500)


async def add_to_cart(
    email: str,
    payload: CartItem,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        cart = await CartService(db).add_item_to_cart(email, payload.model_dump(exclude_none=True))
        return ResponseHelper.success(cart_dto(cart) if cart else None, "Item added to cart")
    except Exception as error:
        return ResponseHelper.error("Failed to add item", error, 400)


async def remove_from_cart(
    email: str,
    product_id: str,
    amount: int = 1,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        await CartService(db).remove_item_from_cart(email, product_id, amount)
        return ResponseHelper.success(None, "Item removed from cart")
    except Exception as error:
        return ResponseHelper.error("Failed to remove item", error, 400)