from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import cart_details_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.operation_schemas import CartItem

router = APIRouter(prefix="/cartdetails", tags=["Cart details"])


@router.get("/{email}")
async def get_cart_details(
    email: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await cart_details_controller.get_cart_details(email, db)


@router.post("/add/{email}")
async def add_to_cart(
    email: str,
    payload: CartItem,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await cart_details_controller.add_to_cart(email, payload, db)


@router.post("/remove/{email}/{product_id}")
async def remove_from_cart(
    email: str,
    product_id: str,
    amount: int = 1,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await cart_details_controller.remove_from_cart(email, product_id, amount, db)