from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.config.database import Base


class Reference(Base):
    __tablename__ = "References"

    Id: Mapped[str] = mapped_column(String(50), primary_key=True)
    Name: Mapped[str] = mapped_column(String(200))
    Description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    SubCategoryId: Mapped[str] = mapped_column(
        String(50), ForeignKey("SubCategories.Id"), nullable=False
    )
    IsActive: Mapped[bool] = mapped_column(Boolean, default=True)
    CreatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    UpdatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    SubCategory: Mapped["SubCategory"] = relationship(back_populates="References")
    Products: Mapped[list["Product"]] = relationship(back_populates="Reference")