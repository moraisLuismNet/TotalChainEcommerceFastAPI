import json
import logging
import random
from datetime import datetime, timedelta
from typing import Any, List, Optional, Tuple

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models import Shipment
from src.domain.repositories.order_repository import OrderRepository
from src.domain.repositories.shipment_repository import ShipmentRepository
from src.domain.schemas.mappers import shipment_dto
from src.services.audit_log_service import AuditLogService

logger = logging.getLogger(__name__)

ORIGIN_ADDRESS = "Alcala de Henares, Madrid, Spain"
ORIGIN_LATITUDE = 40.4817
ORIGIN_LONGITUDE = -3.3644
DESTINATION_ADDRESS = "Valencia, Spain"
DESTINATION_LATITUDE = 39.4699
DESTINATION_LONGITUDE = -0.3763


def _geocode_address(address: str) -> Optional[Tuple[float, float]]:
    if not address or len(address.strip()) < 5:
        return None
    try:
        response = httpx.get(
            "https://nominatim.openstreetmap.org/search",
            params={"format": "json", "q": address.strip(), "limit": 1},
            headers={
                "User-Agent": "TotalChainEcommerceFastAPI/1.0 (luism.desarrollo@gmail.com)",
                "Accept": "application/json",
            },
            timeout=10,
        )
        response.raise_for_status()
        results = response.json()
        if results:
            return float(results[0]["lat"]), float(results[0]["lon"])
    except Exception as error:
        logger.warning("Geocoding failed for %r: %s", address, error)
    return None


class ShipmentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ShipmentRepository(db)
        self.order_repository = OrderRepository(db)
        self.audit_service = AuditLogService(db)

    async def create_shipment(self, order_id: int, user_email: str, destination_address: str) -> Any:
        order = await self.order_repository.get_by_id(order_id)
        if order is None:
            raise ValueError("Order not found")
        tracking_number = self._generate_tracking_number()
        destination_latitude, destination_longitude = DESTINATION_LATITUDE, DESTINATION_LONGITUDE
        geocoded = _geocode_address(destination_address)
        if geocoded:
            destination_latitude, destination_longitude = geocoded
        shipment = await self.repository.create(
            {
                "OrderId": order_id,
                "TrackingNumber": tracking_number,
                "Status": "OutForDelivery",
                "CreatedAt": datetime.utcnow(),
                "OriginAddress": ORIGIN_ADDRESS,
                "DestinationAddress": destination_address,
                "OriginLatitude": ORIGIN_LATITUDE,
                "OriginLongitude": ORIGIN_LONGITUDE,
                "DestinationLatitude": destination_latitude,
                "DestinationLongitude": destination_longitude,
                "UserEmail": user_email,
            }
        )
        await self.db.flush()
        self._simulate_shipment(shipment)
        await self.audit_service.add("Shipment", shipment.Id, "Added", None, json.dumps(shipment_dto(shipment)), "system")
        return shipment_dto(shipment)

    def _generate_tracking_number(self) -> str:
        date_part = datetime.utcnow().strftime("%Y%m%d")
        random_part = f"{random.randint(0, 999999):06d}"
        return f"TCE-{date_part}-{random_part}"

    def _simulate_shipment(self, shipment: Shipment) -> None:
        now = datetime.utcnow()
        created_at = shipment.CreatedAt
        if shipment.Status == "Cancelled":
            return
        dest_lat = shipment.DestinationLatitude or DESTINATION_LATITUDE
        dest_lng = shipment.DestinationLongitude or DESTINATION_LONGITUDE
        elapsed_ms = int((now - created_at).total_seconds() * 1000)

        if elapsed_ms < 60000:
            shipment.Status = "OutForDelivery"
            shipment.currentLatitude = ORIGIN_LATITUDE
            shipment.currentLongitude = ORIGIN_LONGITUDE
            shipment.OutForDeliveryAt = created_at
            shipment.InTransitAt = None
            shipment.DeliveredAt = None
        elif elapsed_ms < 120000:
            shipment.Status = "InTransit"
            shipment.OutForDeliveryAt = created_at
            shipment.InTransitAt = created_at + timedelta(seconds=60)
            shipment.DeliveredAt = None
            ratio = (elapsed_ms - 60000) / 60000
            shipment.currentLatitude = ORIGIN_LATITUDE + (dest_lat - ORIGIN_LATITUDE) * ratio
            shipment.currentLongitude = ORIGIN_LONGITUDE + (dest_lng - ORIGIN_LONGITUDE) * ratio
        else:
            shipment.Status = "Delivered"
            shipment.OutForDeliveryAt = created_at
            shipment.InTransitAt = created_at + timedelta(seconds=60)
            shipment.DeliveredAt = created_at + timedelta(seconds=120)
            shipment.currentLatitude = dest_lat
            shipment.currentLongitude = dest_lng

    async def _to_dto(self, shipment: Optional[Shipment]) -> Optional[dict]:
        if shipment is None:
            return None
        self._simulate_shipment(shipment)
        return shipment_dto(shipment)

    async def get_by_order_id(self, order_id: int) -> Optional[dict]:
        shipment = await self.repository.get_by_order_id(order_id)
        return await self._to_dto(shipment)

    async def get_by_tracking_number(self, tracking_number: str) -> Optional[dict]:
        shipment = await self.repository.get_by_tracking_number(tracking_number)
        return await self._to_dto(shipment)

    async def get_by_user_email(self, user_email: str) -> List[dict]:
        shipments = await self.repository.get_by_user_email(user_email)
        for shipment in shipments:
            self._simulate_shipment(shipment)
        return [shipment_dto(shipment) for shipment in shipments]

    async def get_all(self) -> List[dict]:
        shipments = await self.repository.get_all()
        for shipment in shipments:
            self._simulate_shipment(shipment)
        return [shipment_dto(shipment) for shipment in shipments]

    async def get_by_id(self, shipment_id: int) -> Optional[dict]:
        shipment = await self.repository.get_by_id(shipment_id)
        return await self._to_dto(shipment)

    async def create(self, data: dict, created_by: str = "system") -> dict:
        order_id = data.get("OrderId")
        if not order_id:
            raise ValueError("OrderId is required")
        destination = (
            data.get("DestinationAddress")
            or data.get("ShippingAddress")
            or DESTINATION_ADDRESS
        )
        user_email = data.get("UserEmail") or data.get("Email") or created_by
        return await self.create_shipment(int(order_id), user_email, destination)

    async def update_status(self, shipment_id: int, status: str) -> Optional[dict]:
        shipment = await self.repository.get_by_id(shipment_id)
        if shipment is None:
            return None
        shipment.Status = status
        self._simulate_shipment(shipment)
        await self.repository.update(shipment_id, {"Status": shipment.Status})
        await self.audit_service.add("Shipment", shipment.Id, "Modified", None, json.dumps(shipment_dto(shipment)), "system")
        return shipment_dto(shipment)

    async def cancel(self, shipment_id: int, changed_by: str = "system") -> Optional[dict]:
        shipment = await self.repository.get_by_id(shipment_id)
        if shipment is None:
            return None
        shipment.Status = "Cancelled"
        shipment.CancelledBy = changed_by
        shipment.CancelledAt = datetime.utcnow()
        await self.db.flush()
        await self.audit_service.add("Shipment", shipment.Id, "Cancelled", None, json.dumps(shipment_dto(shipment)), changed_by)
        return shipment_dto(shipment)

    async def get_by_date(self, start: str, end: str) -> List[dict]:
        shipments = await self.repository.get_by_date_range(start, end)
        for shipment in shipments:
            self._simulate_shipment(shipment)
        return [shipment_dto(shipment) for shipment in shipments]