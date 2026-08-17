from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Integer, Boolean, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Cart(Base):
    __tablename__ = "Carts"

    IdCart: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    UserEmail: Mapped[str] = mapped_column(
        String(100), ForeignKey("Users.Email"), unique=True, nullable=False
    )
    TotalPrice: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    Enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    User: Mapped[Optional["User"]] = relationship(back_populates="Cart")
    CartDetails: Mapped[list["CartDetail"]] = relationship(
        back_populates="Cart", cascade="all, delete-orphan"
    )