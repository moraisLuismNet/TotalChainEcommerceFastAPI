from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.config.database import Base


class NotificationQueue(Base):
    __tablename__ = "NotificationQueues"

    NotificationQueueId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    PhoneNumber: Mapped[str] = mapped_column(String(20), nullable=False)
    Message: Mapped[str] = mapped_column(String(500), nullable=False)
    OrderId: Mapped[int] = mapped_column(Integer, ForeignKey("Orders.IdOrder"), nullable=False)
    Status: Mapped[str] = mapped_column(String(50), default="Pending")
    RetryCount: Mapped[int] = mapped_column(Integer, default=0)
    ErrorMessage: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    SentAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    ScheduledAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)