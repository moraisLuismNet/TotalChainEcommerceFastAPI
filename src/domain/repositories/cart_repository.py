from typing import Optional

from sqlalchemy import and_, func, select, true
from sqlalchemy.orm.attributes import set_committed_value

from src.domain.models import Cart, CartDetail, Product
from src.domain.repositories.base import BaseRepository, make_row


class CartRepository(BaseRepository):
    model = Cart
    pk_attr = "IdCart"

    async def get_by_user_email(self, user_email: str) -> Optional[Cart]:
        statement = select(Cart).where(Cart.UserEmail == user_email)
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def get_active_cart(self, user_email: str) -> Optional[Cart]:
        statement = (
            select(Cart)
            .where(and_(Cart.UserEmail == user_email, Cart.Enabled == true()))
        )
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def get_disabled_cart(self, user_email: str) -> Optional[Cart]:
        statement = (
            select(Cart)
            .where(and_(Cart.UserEmail == user_email, Cart.Enabled != true()))
        )
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def get_cart_with_details(self, cart_id: int):
        statement = select(Cart).where(Cart.IdCart == cart_id)
        result = await self.db.execute(statement)
        cart = result.scalars().first()
        if cart is None:
            return None
        return await self._load_details(cart)

    async def get_active_cart_with_details(self, user_email: str):
        cart = await self.get_active_cart(user_email)
        if cart is None:
            return None
        return await self._load_details(cart)

    async def get_cart_by_email_with_details(self, user_email: str):
        cart = await self.get_by_user_email(user_email)
        if cart is None:
            return None
        return await self._load_details(cart)

    async def _load_details(self, cart: Cart):
        statement = select(CartDetail).where(CartDetail.CartId == cart.IdCart)
        details = list((await self.db.execute(statement)).scalars().unique().all())
        if details:
            product_ids = [detail.ProductId for detail in details]
            products = {
                product.Id: product
                for product in (
                    await self.db.execute(select(Product).where(Product.Id.in_(product_ids)))
                ).scalars()
            }
            for detail in details:
                product = products.get(detail.ProductId)
                detail.ProductName = product.Name if product else None
                detail.ProductCode = product.Code if product else None
                detail.ImageProduct = product.ImageProduct if product else None
        set_committed_value(cart, "CartDetails", details)
        return cart

    async def detail_by_cart_and_product(self, cart_id: int, product_id: str) -> Optional[CartDetail]:
        statement = select(CartDetail).where(
            and_(CartDetail.CartId == cart_id, CartDetail.ProductId == product_id)
        )
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def details_by_cart(self, cart_id: int):
        statement = select(CartDetail).where(CartDetail.CartId == cart_id)
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def count_active_items(self, cart_id: int) -> int:
        statement = select(func.coalesce(func.sum(CartDetail.Amount), 0)).where(
            CartDetail.CartId == cart_id
        )
        result = await self.db.execute(statement)
        return int(result.scalar() or 0)

    async def delete_details(self, cart_id: int) -> None:
        details = await self.details_by_cart(cart_id)
        for detail in details:
            await self.db.delete(detail)
        await self.db.flush()