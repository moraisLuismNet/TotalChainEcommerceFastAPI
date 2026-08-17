from typing import Any

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.operation_schemas import ConfirmPayment, CreateCheckoutSession
from src.services.stripe_service import StripeService


async def create_checkout_session(
    payload: CreateCheckoutSession,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        if payload.user_email() is None:
            payload.UserEmail = (user.get("email") or "").__str__()
        data = {
            "Amount": payload.amount_value(),
            "Currency": payload.Currency,
            "UserEmail": payload.user_email(),
        }
        result = await StripeService(db).create_checkout_session(data)
        return ResponseHelper.success(
            {
                "SessionId": result["SessionId"],
                "SessionUrl": result["SessionUrl"],
                "PublishableKey": result["PublishableKey"],
            },
            "Checkout session created",
        )
    except Exception as error:
        return ResponseHelper.error("Error creating checkout session", error, 400)


async def confirm_payment(
    payload: ConfirmPayment,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        session_id = payload.session_identifier()
        order_id = await StripeService(db).confirm_payment(session_id) if session_id else None
        if order_id is None:
            return ResponseHelper.error("Payment confirmation failed", None, 400)
        return ResponseHelper.success({"orderId": order_id}, "Payment confirmed")
    except Exception as error:
        return ResponseHelper.error("Error confirming payment", error, 400)


async def webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        raw_body = await request.body()
        raw_json = raw_body.decode("utf-8") if raw_body else "{}"
        stripe_signature = request.headers.get("stripe-signature")
        handled = await StripeService(db).handle_webhook(raw_json)
        if not handled:
            return ResponseHelper.error("Invalid payload", None, 400)
        return ResponseHelper.success(None, "Webhook processed", 200)
    except Exception as error:
        return ResponseHelper.error("Webhook processing failed", error, 400)