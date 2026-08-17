from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Kardex(Base):
    __tablename__ = "Kardexes"

    Id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ProductId: Mapped[str] = mapped_column(String(50), ForeignKey("Products.Id"), nullable=False)
    Date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    MovementType: Mapped[str] = mapped_column(String(50), nullable=False)
    Quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    StockBefore: Mapped[int] = mapped_column(Integer, nullable=False)
    StockAfter: Mapped[int] = mapped_column(Integer, nullable=False)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    Product: Mapped["Product"] = relationship(back_populates="Kardexes")