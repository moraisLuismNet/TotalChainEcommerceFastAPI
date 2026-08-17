from typing import Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.stock_repository import StockRepository
from src.domain.models import Stock
from src.domain.schemas.mappers import stock_dto


class StockService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = StockRepository(db)

    async def get_all(self) -> List[Any]:
        items = await self.repository.get_all()
        return [stock_dto(item) for item in items]

    async def get_by_product_id(self, product_id: str) -> List[Any]:
        items = await self.repository.get_by_product_id(product_id)
        return [stock_dto(item) for item in items]

    async def get_by_id(self, item_id: str) -> Optional[Stock]:
        return await self.repository.get_by_id(item_id)

    async def create(self, data: dict) -> Stock:
        item_id = data.get("Id") or await self.repository.generate_next_id()
        return await self.repository.create(
            {
                "Id": item_id,
                "ProductId": data["ProductId"],
                "Quantity": data["Quantity"],
                "Warehouse": data.get("Warehouse", "Main Warehouse"),
                "CreatedBy": data.get("CreatedBy", "Admin"),
                "UpdatedBy": data.get("UpdatedBy"),
            }
        )

    async def update(self, item_id: str, data: dict) -> Optional[Stock]:
        updates = {}
        if data.get("Quantity") is not None:
            updates["Quantity"] = data["Quantity"]
        if data.get("Warehouse") is not None:
            updates["Warehouse"] = data["Warehouse"]
        return await self.repository.update(item_id, updates)

    async def delete(self, item_id: str) -> bool:
        return await self.repository.delete(item_id)