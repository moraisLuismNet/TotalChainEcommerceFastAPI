from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.core.config.database import Base


class AuditLog(Base):
    __tablename__ = "AuditLogs"

    Id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    EntityName: Mapped[str] = mapped_column(String(100), nullable=False)
    EntityId: Mapped[str] = mapped_column(String(100), nullable=False)
    Action: Mapped[str] = mapped_column(String(50), nullable=False)
    OldValues: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    NewValues: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ChangedBy: Mapped[str] = mapped_column(String(100), nullable=False)
    ChangedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)