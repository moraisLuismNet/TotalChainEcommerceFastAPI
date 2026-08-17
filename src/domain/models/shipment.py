from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Shipment(Base):
    __tablename__ = "Shipments"

    Id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    OrderId: Mapped[int] = mapped_column(Integer, ForeignKey("Orders.IdOrder"), nullable=False)
    TrackingNumber: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    Status: Mapped[str] = mapped_column(String(50), nullable=False)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    OutForDeliveryAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    InTransitAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    DeliveredAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    OriginAddress: Mapped[str] = mapped_column(String(500), nullable=False)
    DestinationAddress: Mapped[str] = mapped_column(String(500), nullable=False)
    OriginLatitude: Mapped[float] = mapped_column(Float, nullable=False)
    OriginLongitude: Mapped[float] = mapped_column(Float, nullable=False)
    DestinationLatitude: Mapped[float] = mapped_column(Float, nullable=False)
    DestinationLongitude: Mapped[float] = mapped_column(Float, nullable=False)
    UserEmail: Mapped[str] = mapped_column(String(100), nullable=False)

    Order: Mapped["Order"] = relationship()