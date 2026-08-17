from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Product(Base):
    __tablename__ = "Products"

    Id: Mapped[str] = mapped_column(String(50), primary_key=True)
    Code: Mapped[str] = mapped_column(String(100))
    Name: Mapped[str] = mapped_column(String(200))
    Description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ImageProduct: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ReferenceId: Mapped[str] = mapped_column(
        String(50), ForeignKey("References.Id"), nullable=False
    )
    UnitPrice: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    CostPrice: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    MinStock: Mapped[int] = mapped_column(Integer, default=5)
    IsActive: Mapped[bool] = mapped_column(Boolean, default=True)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    Reference: Mapped["Reference"] = relationship(back_populates="Products")
    Stocks: Mapped[list["Stock"]] = relationship(back_populates="Product")
    Kardexes: Mapped[list["Kardex"]] = relationship(back_populates="Product")