from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm.attributes import set_committed_value

from src.domain.models import Order, OrderDetail, Product
from src.domain.repositories.base import BaseRepository, make_row


class OrderRepository(BaseRepository):
    model = Order
    pk_attr = "IdOrder"

    async def get_by_id(self, order_id: int) -> Optional[Order]:
        return await self.db.get(Order, order_id)

    async def get_by_stripe_session_id(self, session_id: str) -> Optional[Order]:
        statement = select(Order).where(Order.StripeSessionId == session_id)
        return (await self.db.execute(statement)).scalars().first()

    async def get_with_details(self, order_id: int):
        order = await self.db.get(Order, order_id)
        if order is None:
            return None
        return await self._load_details(order)

    async def _load_details(self, order: Order):
        statement = select(OrderDetail).where(OrderDetail.OrderId == order.IdOrder)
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
                set_committed_value(detail, "Product", product)
                detail.ProductName = product.Name if product else None
                detail.ProductCode = product.Code if product else None
        set_committed_value(order, "OrderDetails", details)
        return order

    async def get_by_user_email(self, user_email: str):
        statement = (
            select(Order)
            .where(Order.UserEmail == user_email)
            .order_by(Order.OrderDate.desc(), Order.IdOrder.desc())
        )
        orders = list((await self.db.execute(statement)).scalars().unique().all())
        return [await self._load_details(o) for o in orders]

    async def get_all_orders(self):
        statement = select(Order).order_by(Order.OrderDate.desc(), Order.IdOrder.desc())
        orders = list((await self.db.execute(statement)).scalars().unique().all())
        return [await self._load_details(o) for o in orders]

    async def details_by_order(self, order_id: int):
        statement = select(OrderDetail).where(OrderDetail.OrderId == order_id)
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def delete_details(self, order_id: int) -> None:
        details = await self.details_by_order(order_id)
        for detail in details:
            await self.db.delete(detail)
        await self.db.flush()