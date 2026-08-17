from datetime import datetime
from decimal import Decimal

from sqlalchemy import Integer, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class CartDetail(Base):
    __tablename__ = "CartDetails"

    IdCartDetail: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    CartId: Mapped[int] = mapped_column(Integer, ForeignKey("Carts.IdCart"), nullable=False)
    ProductId: Mapped[str] = mapped_column(String(50), ForeignKey("Products.Id"), nullable=False)
    Amount: Mapped[int] = mapped_column(Integer, default=1)
    Price: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    Cart: Mapped["Cart"] = relationship(back_populates="CartDetails")
    Product: Mapped["Product"] = relationship()