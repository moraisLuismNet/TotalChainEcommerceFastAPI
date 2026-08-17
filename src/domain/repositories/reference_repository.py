from typing import Any

from sqlalchemy import func, select

from src.domain.models import Product, Reference, SubCategory
from src.domain.repositories.base import BaseRepository, make_row


class ReferenceRepository(BaseRepository):
    model = Reference
    pk_attr = "Id"

    async def get_all_with_details(self):
        statement = (
            select(
                Reference,
                func.count(Product.Id).label("ProductCount"),
            )
            .outerjoin(Product, Product.ReferenceId == Reference.Id)
            .group_by(Reference.Id)
            .order_by(Reference.Name)
        )
        rows = (await self.db.execute(statement)).unique().all()
        sub_ids = {row[0].SubCategoryId for row in rows}
        subs = {
            sub.Id: sub
            for sub in (
                await self.db.execute(select(SubCategory).where(SubCategory.Id.in_(sub_ids)))
            ).scalars()
        }
        results = []
        for row in rows:
            ref = row[0]
            sub = subs.get(ref.SubCategoryId)
            results.append(make_row({
                "Id": ref.Id,
                "Name": ref.Name,
                "Description": ref.Description,
                "SubCategoryId": ref.SubCategoryId,
                "SubCategoryName": sub.Name if sub else None,
                "IsActive": ref.IsActive,
                "CreatedAt": ref.CreatedAt,
                "UpdatedAt": ref.UpdatedAt,
                "ProductCount": row[1],
            }))
        return results

    async def get_by_sub_category_id(self, sub_category_id: str):
        statement = select(Reference).where(Reference.SubCategoryId == sub_category_id).order_by(Reference.Name)
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_product_count(self, reference_id: str) -> int:
        statement = (
            select(func.count()).select_from(Product).where(Product.ReferenceId == reference_id)
        )
        result = await self.db.execute(statement)
        return int(result.scalar() or 0)

    async def search_by_name(self, text: str):
        like = f"%{text}%"
        statement = select(Reference).where(func.lower(Reference.Name).like(func.lower(like)))
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_sorted_by_name(self, ascending: bool = True):
        statement = select(Reference)
        statement = statement.order_by(Reference.Name.asc() if ascending else Reference.Name.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def generate_next_id(self) -> str:
        from src.domain.repositories.base import unscoped_get_next_prefixed_id

        return await unscoped_get_next_prefixed_id(self.db, Reference, "Id", "ref")