from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class User(Base):
    __tablename__ = "Users"

    Email: Mapped[str] = mapped_column(String(100), primary_key=True)
    Name: Mapped[str] = mapped_column(String(200))
    Password: Mapped[str] = mapped_column(String(500))
    Role: Mapped[str] = mapped_column(String(50), default="User")
    Salt: Mapped[str] = mapped_column(String(500))
    Address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    PhoneNumber: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    CartId: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    Cart: Mapped[Optional["Cart"]] = relationship(
        back_populates="User", foreign_keys="[Cart.UserEmail]", uselist=False
    )
    Orders: Mapped[list["Order"]] = relationship(
        back_populates="User", foreign_keys="[Order.UserEmail]"
    )