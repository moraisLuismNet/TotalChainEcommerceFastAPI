from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.cart_repository import CartRepository


class CartDetailService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = CartRepository(db)

    async def get_cart_details_by_cart_id(self, cart_id: int) -> List:
        return await self.repository.details_by_cart(cart_id)