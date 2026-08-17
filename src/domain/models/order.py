from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Integer, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Order(Base):
    __tablename__ = "Orders"

    IdOrder: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    OrderDate: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    PaymentMethod: Mapped[str] = mapped_column(String(50), default="Credit Card")
    Total: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    UserEmail: Mapped[str] = mapped_column(String(100), ForeignKey("Users.Email"), nullable=False)
    CartId: Mapped[int] = mapped_column(Integer, ForeignKey("Carts.IdCart"), nullable=False)
    Status: Mapped[Optional[str]] = mapped_column(String(50), default="pending")
    StripeSessionId: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    User: Mapped["User"] = relationship(back_populates="Orders")
    OrderDetails: Mapped[list["OrderDetail"]] = relationship(
        back_populates="Order", cascade="all, delete-orphan"
    )