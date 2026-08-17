from typing import Any

from sqlalchemy import func, select

from src.domain.models import Category, SubCategory
from src.domain.repositories.base import BaseRepository


class CategoryRepository(BaseRepository):
    model = Category
    pk_attr = "Id"

    async def get_all_with_count(self):
        statement = (
            select(
                Category,
                func.count(SubCategory.Id).label("SubCategoryCount"),
            )
            .outerjoin(SubCategory, SubCategory.CategoryId == Category.Id)
            .group_by(Category.Id)
            .order_by(Category.Name)
        )
        rows = (await self.db.execute(statement)).unique().all()
        return [(row[0], row[1]) for row in rows]

    async def get_subcategory_count(self, category_id: str) -> int:
        statement = (
            select(func.count())
            .select_from(SubCategory)
            .where(SubCategory.CategoryId == category_id)
        )
        result = await self.db.execute(statement)
        return int(result.scalar() or 0)

    async def search_by_name(self, text: str):
        like = f"%{text}%"
        statement = select(Category).where(func.lower(Category.Name).like(func.lower(like)))
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def get_sorted_by_name(self, ascending: bool = True):
        statement = select(Category)
        statement = statement.order_by(Category.Name.asc() if ascending else Category.Name.desc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def generate_next_id(self) -> str:
        from src.domain.repositories.base import unscoped_get_next_prefixed_id

        return await unscoped_get_next_prefixed_id(self.db, Category, "Id", "cat")