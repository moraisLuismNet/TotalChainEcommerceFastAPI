from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.core.config.database import Base


class EmailQueue(Base):
    __tablename__ = "EmailQueues"

    IdEmailQueue: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ToEmail: Mapped[str] = mapped_column(String(255), nullable=False)
    Subject: Mapped[str] = mapped_column(String(255), nullable=False)
    Body: Mapped[str] = mapped_column(Text, nullable=False)
    EmailType: Mapped[str] = mapped_column(String(50), nullable=False)
    ScheduledSendTime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    SentAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    ErrorMessage: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True, default="")
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    OrderId: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)