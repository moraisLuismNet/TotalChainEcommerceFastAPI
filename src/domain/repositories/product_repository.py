from datetime import datetime
from typing import Any, List, Optional

from sqlalchemy import case, func, select, true
from sqlalchemy.orm import aliased

from src.domain.models import Cart, CartDetail, Category, Product, Reference, Stock, SubCategory
from src.domain.repositories.base import BaseRepository, make_row


class ProductRepository(BaseRepository):
    model = Product
    pk_attr = "Id"

    async def _stock_totals(self, product_ids: Optional[List[str]] = None) -> dict:
        stock_stmt = select(Stock.ProductId, func.coalesce(func.sum(Stock.Quantity), 0)).group_by(
            Stock.ProductId
        )
        if product_ids:
            stock_stmt = stock_stmt.where(Stock.ProductId.in_(product_ids))
        cart_stmt = (
            select(
                CartDetail.ProductId,
                func.coalesce(func.sum(CartDetail.Amount), 0),
            )
            .join(Cart, CartDetail.CartId == Cart.IdCart)
            .where(Cart.Enabled == true())
            .group_by(CartDetail.ProductId)
        )
        if product_ids:
            cart_stmt = cart_stmt.where(CartDetail.ProductId.in_(product_ids))

        stock_rows = (await self.db.execute(stock_stmt)).all()
        cart_rows = (await self.db.execute(cart_stmt)).all()

        stock_total = {product_id: int(qty) for product_id, qty in stock_rows}
        cart_reserved = {product_id: int(qty) for product_id, qty in cart_rows}

        available = {}
        for product_id in set(stock_total) | set(cart_reserved):
            available[product_id] = max(0, stock_total.get(product_id, 0) - cart_reserved.get(product_id, 0))
        return {"stock": stock_total, "reserved": cart_reserved, "available": available}

    async def _to_dtos(self, products: List[Any]) -> List[Any]:
        if not products:
            return []
        ids = [product.Id for product in products]
        totals = await self._stock_totals(ids)

        reference_ids = [product.ReferenceId for product in products]
        refs = {
            ref.Id: ref
            for ref in (
                await self.db.execute(select(Reference).where(Reference.Id.in_(reference_ids)))
            ).scalars()
        }
        sub_ids = {ref.SubCategoryId for ref in refs.values()}
        subs = {
            sub.Id: sub
            for sub in (
                await self.db.execute(select(SubCategory).where(SubCategory.Id.in_(sub_ids)))
            ).scalars()
        }
        cat_ids = {sub.CategoryId for sub in subs.values()}
        cats = {
            cat.Id: cat
            for cat in (
                await self.db.execute(select(Category).where(Category.Id.in_(cat_ids)))
            ).scalars()
        }

        rows = []
        for product in products:
            ref = refs.get(product.ReferenceId)
            sub = subs.get(ref.SubCategoryId) if ref else None
            cat = cats.get(sub.CategoryId) if sub else None
            rows.append(
                make_row(
                    {
                        "Id": product.Id,
                        "Code": product.Code,
                        "Name": product.Name,
                        "Description": product.Description,
                        "ImageProduct": product.ImageProduct,
                        "ReferenceId": product.ReferenceId,
                        "ReferenceName": ref.Name if ref else None,
                        "SubCategoryName": sub.Name if sub else None,
                        "CategoryName": cat.Name if cat else None,
                        "UnitPrice": product.UnitPrice,
                        "CostPrice": product.CostPrice,
                        "MinStock": product.MinStock,
                        "IsActive": product.IsActive,
                        "TotalStock": totals["available"].get(product.Id, 0),
                        "CreatedAt": product.CreatedAt,
                        "UpdatedAt": product.UpdatedAt,
                    }
                )
            )
        return rows

    async def get_all_products(self) -> List[Any]:
        products = list(
            (
                await self.db.execute(select(Product).order_by(Product.Name))
            ).scalars().unique().all()
        )
        return await self._to_dtos(products)

    async def get_by_id_async(self, item_id: str) -> Optional[Any]:
        product = await self.db.get(Product, item_id)
        if product is None:
            return None
        rows = await self._to_dtos([product])
        return rows[0]

    async def get_plain_by_id(self, item_id: str) -> Optional[Any]:
        return await self.db.get(Product, item_id)

    async def get_by_reference_id(self, reference_id: str) -> List[Any]:
        products = list(
            (
                await self.db.execute(
                    select(Product).where(Product.ReferenceId == reference_id).order_by(Product.Name)
                )
            ).scalars().unique().all()
        )
        return await self._to_dtos(products)

    async def search_by_name(self, text: str) -> List[Any]:
        like = f"%{text}%"
        products = list(
            (
                await self.db.execute(
                    select(Product).where(func.lower(Product.Name).like(func.lower(like)))
                )
            ).scalars().unique().all()
        )
        return await self._to_dtos(products)

    async def search_by_code(self, code: str) -> List[Any]:
        like = f"%{code}%"
        products = list(
            (
                await self.db.execute(
                    select(Product).where(func.lower(Product.Code).like(func.lower(like)))
                )
            ).scalars().unique().all()
        )
        return await self._to_dtos(products)

    async def get_sorted_by_name(self, ascending: bool = True) -> List[Any]:
        statement = select(Product)
        statement = statement.order_by(Product.Name.asc() if ascending else Product.Name.desc())
        products = list((await self.db.execute(statement)).scalars().unique().all())
        return await self._to_dtos(products)

    async def reference_exists(self, reference_id: str) -> bool:
        statement = (
            select(func.count()).select_from(Reference).where(Reference.Id == reference_id)
        )
        result = await self.db.execute(statement)
        return (result.scalar() or 0) > 0

    async def get_pure_stock_total(self, product_id: str) -> int:
        statement = select(func.coalesce(func.sum(Stock.Quantity), 0)).where(
            Stock.ProductId == product_id
        )
        result = await self.db.execute(statement)
        return int(result.scalar() or 0)

    async def get_available_stock(self, product_id: str) -> int:
        totals = await self._stock_totals([product_id])
        return int(totals["available"].get(product_id, 0))

    async def generate_next_id(self) -> str:
        return await self._next_id("prod")

    async def generate_next_stock_id(self) -> str:
        return await self._next_id("stk")

    async def _next_id(self, prefix: str) -> str:
        model = Stock if prefix == "stk" else Product
        return await self._prefixed_id(model, prefix)

    async def _prefixed_id(self, model, prefix: str) -> str:
        from src.domain.repositories.base import unscoped_get_next_prefixed_id

        return await unscoped_get_next_prefixed_id(self.db, model, "Id", prefix)