from typing import Any

from sqlalchemy import func, select

from src.domain.models import Reference, SubCategory
from src.domain.repositories.base import BaseRepository, make_row


class SubCategoryRepository(BaseRepository):
    model = SubCategory
    pk_attr = "Id"

    async def get_all_with_details(self):
        statement = (
            select(
                SubCategory,
                SubCategory.CategoryId.label("CategoryId"),
                func.count(Reference.Id).label("ReferenceCount"),
            )
            .outerjoin(Reference, Reference.SubCategoryId == SubCategory.Id)
            .group_by(SubCategory.Id)
            .order_by(SubCategory.Name)
        )
        rows = (await self.db.execute(statement)).unique().all()
        results = []
        for row in rows:
            sub = row[0]
            results.append(make_row({
                "Id": sub.Id,
                "Name": sub.Name,
                "Description": sub.Description,
                "CategoryId": sub.CategoryId,
                "IsActive": sub.IsActive,
                "CategoryName": None,
                "CreatedAt": sub.CreatedAt,
                "UpdatedAt": sub.UpdatedAt,
                "ReferenceCount": row[2],
            }))
        return results

    async def get_by_category_id(self, category_id: str):
        statement = select(SubCategory).where(SubCategory.CategoryId == category_id).order_by(SubCategory.Name)
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_reference_count(self, subcategory_id: str) -> int:
        statement = (
            select(func.count())
            .select_from(Reference)
            .where(Reference.SubCategoryId == subcategory_id)
        )
        result = await self.db.execute(statement)
        return int(result.scalar() or 0)

    async def search_by_name(self, text: str):
        like = f"%{text}%"
        statement = select(SubCategory).where(func.lower(SubCategory.Name).like(func.lower(like)))
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_sorted_by_name(self, ascending: bool = True):
        statement = select(SubCategory)
        statement = statement.order_by(SubCategory.Name.asc() if ascending else SubCategory.Name.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def generate_next_id(self) -> str:
        from src.domain.repositories.base import unscoped_get_next_prefixed_id

        return await unscoped_get_next_prefixed_id(self.db, SubCategory, "Id", "sub")