from datetime import datetime
from decimal import Decimal

from sqlalchemy import Integer, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class OrderDetail(Base):
    __tablename__ = "OrderDetails"

    IdOrderDetail: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    OrderId: Mapped[int] = mapped_column(Integer, ForeignKey("Orders.IdOrder"), nullable=False)
    ProductId: Mapped[str] = mapped_column(String(50), ForeignKey("Products.Id"), nullable=False)
    Amount: Mapped[int] = mapped_column(Integer, nullable=False)
    Price: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    Order: Mapped["Order"] = relationship(back_populates="OrderDetails")
    Product: Mapped["Product"] = relationship()