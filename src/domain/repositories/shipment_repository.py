from typing import Optional

from sqlalchemy import and_, select

from src.domain.models import Shipment
from src.domain.repositories.base import BaseRepository


class ShipmentRepository(BaseRepository):
    model = Shipment
    pk_attr = "Id"

    async def get_by_order_id(self, order_id: int) -> Optional[Shipment]:
        statement = select(Shipment).where(Shipment.OrderId == order_id)
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def get_by_tracking_number(self, tracking_number: str) -> Optional[Shipment]:
        statement = select(Shipment).where(Shipment.TrackingNumber == tracking_number)
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def get_by_user_email(self, user_email: str):
        statement = (
            select(Shipment)
            .where(Shipment.UserEmail == user_email)
            .order_by(Shipment.CreatedAt.desc())
        )
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_all(self):
        statement = select(Shipment).order_by(Shipment.CreatedAt.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_by_id(self, shipment_id: int) -> Optional[Shipment]:
        return await self.db.get(Shipment, shipment_id)

    async def get_by_date_range(self, start: str, end: str):
        from datetime import datetime

        start_dt = datetime.fromisoformat(start.replace("Z", "+00:00")).replace(tzinfo=None)
        end_dt = datetime.fromisoformat(end.replace("Z", "+00:00")).replace(tzinfo=None)
        statement = (
            select(Shipment)
            .where(and_(Shipment.CreatedAt >= start_dt, Shipment.CreatedAt <= end_dt))
            .order_by(Shipment.CreatedAt.desc())
        )
        return list((await self.db.execute(statement)).scalars().unique().all())