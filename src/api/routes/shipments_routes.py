from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.controllers import shipments_controller
from src.api.dependencies.auth import auth_middleware
from src.core.config.database import get_db
from src.domain.schemas.operation_schemas import ShipmentCreate

router = APIRouter(prefix="/shipments", tags=["Shipments"])


@router.get("")
async def get_all(
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.get_all(user, db)


@router.get("/order/{order_id}")
async def get_by_order_id(
    order_id: int,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.get_by_order_id(order_id, db)


@router.get("/tracking/{tracking_number}")
async def get_by_tracking_number(
    tracking_number: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.get_by_tracking_number(tracking_number, db)


@router.get("/my")
async def get_my_shipments(
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.get_my_shipments(user, db)


@router.get("/id/{shipment_id}", include_in_schema=False)
async def get_by_id(shipment_id: int, db: AsyncSession = Depends(get_db)):
    return await shipments_controller.get_by_id(shipment_id, db)


@router.get("/email/{email}", include_in_schema=False)
async def get_by_email(email: str, db: AsyncSession = Depends(get_db)):
    return await shipments_controller.get_by_email(email, db)


@router.get("/date", include_in_schema=False)
async def get_by_date(
    start: Optional[str] = None,
    end: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.get_by_date(start, end, db)


@router.post("", include_in_schema=False)
async def create(
    payload: ShipmentCreate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.create(payload, user, db)


@router.patch("/status/{shipment_id}", include_in_schema=False)
async def update_status(
    shipment_id: int,
    payload: shipments_controller.ShipmentStatusUpdate,
    user: dict = Depends(auth_middleware("Admin")),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.update_status(shipment_id, payload, user, db)


@router.delete("/cancel/{shipment_id}", include_in_schema=False)
async def cancel(
    shipment_id: str,
    user: dict = Depends(auth_middleware()),
    db: AsyncSession = Depends(get_db),
):
    return await shipments_controller.cancel(shipment_id, user, db)