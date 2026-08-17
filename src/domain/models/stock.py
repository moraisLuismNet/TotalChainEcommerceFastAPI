from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Stock(Base):
    __tablename__ = "Stocks"

    Id: Mapped[str] = mapped_column(String(50), primary_key=True)
    ProductId: Mapped[str] = mapped_column(
        String(50), ForeignKey("Products.Id"), nullable=False
    )
    Quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    Warehouse: Mapped[str] = mapped_column(String(200))
    CreatedBy: Mapped[str] = mapped_column(String(100))
    UpdatedBy: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    Product: Mapped["Product"] = relationship(back_populates="Stocks")