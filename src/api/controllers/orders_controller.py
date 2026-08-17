from typing import Any, Optional

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.mappers import order_dto
from src.services.order_service import OrderService


class OrderFromCartBody(BaseModel):
    PaymentMethod: Optional[str] = "Credit Card"


async def get_all_orders(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        orders = await OrderService(db).get_all()
        return ResponseHelper.success(orders, "Orders retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve orders", error, 500)


async def get_orders(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        if not email or not email.strip():
            return ResponseHelper.error("Email is required", None, 400)
        orders = await OrderService(db).get_by_user_email(email)
        return ResponseHelper.success(orders, "User orders retrieved")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def create_order_from_cart(
    email: str,
    payload: Optional[OrderFromCartBody] = None,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        payment_method = (payload.PaymentMethod if payload else None) or "Credit Card"
        changed_by = (user.get("email") if user else None) or "system"
        order = await OrderService(db).create_order_from_cart(email, payment_method, changed_by)
        if order is None:
            return ResponseHelper.error("Failed to create order", None, 400)
        return ResponseHelper.success(order_dto(order), "Order created from cart", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create order", error, 400)


async def cancel_order(
    order_id: int,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        user_email = user.get("email")
        if not user_email:
            return ResponseHelper.error("Authentication required", None, 401)
        if not order_id:
            return ResponseHelper.error("Valid order ID is required", None, 400)
        result = await OrderService(db).cancel_order(int(order_id), user_email)
        if result.get("success") is False:
            return ResponseHelper.error(result.get("message", "Cancellation already in progress"), None, 400)
        return ResponseHelper.success(
            {
                "orderId": result["orderId"],
                "itemsRestored": result["itemsRestored"],
                "cartId": result["cartId"],
            },
            "Order cancelled and cart restored",
        )
    except ValueError as error:
        return ResponseHelper.error(str(error), None, 400)
    except Exception as error:
        return ResponseHelper.error("Failed to cancel order", error, 500)