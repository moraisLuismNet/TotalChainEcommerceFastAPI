from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import payment_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.operation_schemas import ConfirmPayment, CreateCheckoutSession

router = APIRouter(prefix="/payments", tags=["Payment"])


@router.post("/create-checkout-session")
async def create_checkout_session(
    payload: CreateCheckoutSession,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await payment_controller.create_checkout_session(payload, user, db)


@router.post("/confirm")
async def confirm_payment(
    payload: ConfirmPayment,
    db: AsyncSession = Depends(get_db),
):
    return await payment_controller.confirm_payment(payload, db)


@router.post("/webhook")
async def webhook(request: Request, db: AsyncSession = Depends(get_db)):
    return await payment_controller.webhook(request, db)