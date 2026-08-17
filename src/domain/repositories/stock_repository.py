from typing import Optional

from sqlalchemy import select

from src.domain.models import Stock
from src.domain.repositories.base import BaseRepository, unscoped_get_next_prefixed_id


class StockRepository(BaseRepository):
    model = Stock
    pk_attr = "Id"

    async def get_by_product_id(self, product_id: str):
        statement = (
            select(Stock).where(Stock.ProductId == product_id).order_by(Stock.CreatedAt.desc())
        )
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_by_id(self, item_id: str) -> Optional[Stock]:
        return await self.db.get(Stock, item_id)

    async def generate_next_id(self) -> str:
        return await unscoped_get_next_prefixed_id(self.db, Stock, "Id", "stk")