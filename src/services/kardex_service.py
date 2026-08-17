from typing import Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models import Kardex
from src.domain.repositories.kardex_repository import KardexRepository
from src.domain.repositories.product_repository import ProductRepository
from src.domain.repositories.stock_repository import StockRepository
from src.domain.schemas.mappers import kardex_dto


class KardexService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = KardexRepository(db)
        self.product_repository = ProductRepository(db)
        self.stock_repository = StockRepository(db)

    async def register_entry(self, product_id: str, quantity: int) -> Any:
        product = await self.product_repository.get_plain_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} not found")
        current_stock = await self.product_repository.get_available_stock(product_id)
        stock_after = current_stock + quantity
        kardex = await self.repository.create(
            {
                "ProductId": product_id,
                "MovementType": "Purchase",
                "Quantity": quantity,
                "StockBefore": current_stock,
                "StockAfter": stock_after,
            }
        )
        await self.db.flush()
        stock_id = await self.stock_repository.generate_next_id()
        await self.stock_repository.create(
            {
                "Id": stock_id,
                "ProductId": product_id,
                "Quantity": quantity,
                "Warehouse": "Main",
                "CreatedBy": "kardex",
            }
        )
        await self.db.flush()
        return kardex

    async def register_exit(self, product_id: str, quantity: int) -> Any:
        product = await self.product_repository.get_plain_by_id(product_id)
        if product is None:
            raise ValueError(f"Product with ID {product_id} not found")
        current_stock = await self.product_repository.get_available_stock(product_id)
        if current_stock < quantity:
            raise ValueError("Insufficient stock")
        stock_after = current_stock - quantity
        kardex = await self.repository.create(
            {
                "ProductId": product_id,
                "MovementType": "Sale",
                "Quantity": quantity,
                "StockBefore": current_stock,
                "StockAfter": stock_after,
            }
        )
        await self.db.flush()
        stock_id = await self.stock_repository.generate_next_id()
        await self.stock_repository.create(
            {
                "Id": stock_id,
                "ProductId": product_id,
                "Quantity": -quantity,
                "Warehouse": "Main",
                "CreatedBy": "kardex",
            }
        )
        await self.db.flush()
        return kardex

    async def get_current_stock(self, product_id: str) -> int:
        return await self.product_repository.get_available_stock(product_id)

    async def get_all(self) -> List[Any]:
        items = await self.repository.get_all()
        return [kardex_dto(item) for item in items]

    async def get_by_product_id(self, product_id: str) -> List[Any]:
        items = await self.repository.get_by_product_id(product_id)
        return [kardex_dto(item) for item in items]