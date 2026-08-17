from typing import Optional

from sqlalchemy import select

from src.domain.models import Kardex
from src.domain.repositories.base import BaseRepository


class KardexRepository(BaseRepository):
    model = Kardex
    pk_attr = "Id"

    async def get_by_product_id(self, product_id: str):
        statement = (
            select(Kardex).where(Kardex.ProductId == product_id).order_by(Kardex.Date.desc())
        )
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_all(self):
        statement = select(Kardex).order_by(Kardex.Date.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())