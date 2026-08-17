from typing import Any, Optional

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.core.helpers.response_helper import ResponseHelper
from src.domain.schemas.operation_schemas import ShipmentCreate
from src.services.shipment_service import ShipmentService


class ShipmentStatusUpdate(BaseModel):
    ShipmentStatus: str


async def get_all(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        shipments = await ShipmentService(db).get_all()
        return ResponseHelper.success(shipments, "Shipments retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve shipments", error, 500)


async def get_by_order_id(order_id: int, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        shipment = await ShipmentService(db).get_by_order_id(int(order_id))
        if shipment is None:
            return ResponseHelper.error("Shipment not found", None, 404)
        return ResponseHelper.success(shipment, "Shipment retrieved")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def get_by_tracking_number(tracking_number: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        shipment = await ShipmentService(db).get_by_tracking_number(tracking_number)
        if shipment is None:
            return ResponseHelper.error("Shipment not found", None, 404)
        return ResponseHelper.success(shipment, "Shipment retrieved")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def get_my_shipments(
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        user_email = (user or {}).get("email")
        if not user_email:
            return ResponseHelper.error("User not authenticated", None, 401)
        shipments = await ShipmentService(db).get_by_user_email(user_email)
        return ResponseHelper.success(shipments, "Your shipments retrieved")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def get_by_id(shipment_id: int, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        shipment = await ShipmentService(db).get_by_id(int(shipment_id))
        if shipment is None:
            return ResponseHelper.error("Shipment not found", None, 404)
        return ResponseHelper.success(shipment, "Shipment found")
    except Exception as error:
        return ResponseHelper.error("Server error", error, 500)


async def get_by_email(email: str, db: AsyncSession = Depends(get_db)) -> Any:
    try:
        if not email or not email.strip():
            return ResponseHelper.error("Email is required", None, 400)
        shipments = await ShipmentService(db).get_by_user_email(email)
        if not shipments:
            return ResponseHelper.error("Shipments not found", None, 404)
        return ResponseHelper.success(shipments, "Shipments retrieved successfully")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve shipments", error, 500)


async def get_by_date(
    start: Optional[str] = None,
    end: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        if not start or not end:
            return ResponseHelper.error("Start date and end date are required", None, 400)
        shipments = await ShipmentService(db).get_by_date(start, end)
        return ResponseHelper.success(shipments, "Shipments by date")
    except Exception as error:
        return ResponseHelper.error("Failed to retrieve shipments", error, 500)


async def create(
    payload: ShipmentCreate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        data = payload.model_dump(exclude_none=True)
        shipment = await ShipmentService(db).create(data, user.get("email") or "system")
        return ResponseHelper.success(shipment, "Admin shipment created", 201)
    except Exception as error:
        return ResponseHelper.error("Failed to create shipment", error, 400)


async def update_status(
    shipment_id: int,
    payload: ShipmentStatusUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        shipment = await ShipmentService(db).update_status(int(shipment_id), payload.ShipmentStatus)
        if shipment is None:
            return ResponseHelper.error("Shipment not found", None, 404)
        return ResponseHelper.success(shipment, "Shipment status updated")
    except Exception as error:
        return ResponseHelper.error("Failed to update status", error, 400)


async def cancel(
    shipment_id: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
) -> Any:
    try:
        if not shipment_id or int(shipment_id) <= 0:
            return ResponseHelper.error("Valid shipment ID is required", None, 400)
        shipment = await ShipmentService(db).cancel(int(shipment_id), user.get("email") or "system")
        if shipment is None:
            return ResponseHelper.error("Shipment not found", None, 404)
        return ResponseHelper.success(shipment, "Shipment cancelled")
    except Exception as error:
        return ResponseHelper.error("Failed to cancel shipment", error, 400)