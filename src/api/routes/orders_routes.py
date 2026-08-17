from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import orders_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("")
async def get_all_orders(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await orders_controller.get_all_orders(user, db)


@router.get("/{email}")
async def get_orders(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await orders_controller.get_orders(email, db)


@router.post("/from-cart/{email}")
async def create_order_from_cart(
    email: str,
    payload: Optional[orders_controller.OrderFromCartBody] = None,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await orders_controller.create_order_from_cart(email, payload, user, db)


@router.post("/cancel/{order_id}")
async def cancel_order(
    order_id: int,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await orders_controller.cancel_order(order_id, user, db)