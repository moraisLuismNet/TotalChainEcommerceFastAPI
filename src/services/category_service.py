import json
from typing import Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.category_repository import CategoryRepository
from src.domain.schemas.mappers import category_dto
from src.services.audit_log_service import AuditLogService


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = CategoryRepository(db)
        self.audit_service = AuditLogService(db)

    async def create(self, data: dict, changed_by: str) -> Any:
        item_id = data.get("Id") or await self.repository.generate_next_id()
        category = await self.repository.create(
            {
                "Id": item_id,
                "Name": data["Name"],
                "Description": data.get("Description"),
                "IsActive": data.get("IsActive", True),
            }
        )
        await self.audit_service.add("Category", item_id, "Added", None, json.dumps(category_dto(category)), changed_by)
        return category

    async def get_all(self) -> List[Any]:
        rows = await self.repository.get_all_with_count()
        return [
            {"Id": category.Id, "Name": category.Name, "Description": category.Description,
             "IsActive": category.IsActive, "SubCategoryCount": count}
            for category, count in rows
        ]

    async def get_by_id(self, item_id: str) -> Optional[Any]:
        category = await self.repository.get_by_id(item_id)
        return category

    async def search_by_name(self, text: str) -> List[Any]:
        return await self.repository.search_by_name(text)

    async def get_sorted(self, ascending: bool = True) -> List[Any]:
        return await self.repository.get_sorted_by_name(ascending)

    async def update(self, item_id: str, data: dict, changed_by: str) -> Optional[Any]:
        category = await self.repository.get_by_id(item_id)
        if category is None:
            return None
        old_values = json.dumps(category_dto(category))
        await self.repository.update(
            item_id,
            {
                "Name": data.get("Name", category.Name),
                "Description": data.get("Description", category.Description),
                "IsActive": data.get("IsActive", category.IsActive),
            },
        )
        await self.audit_service.add("Category", item_id, "Modified", old_values, json.dumps(category_dto(category)), changed_by)
        return category

    async def delete(self, item_id: str, changed_by: str) -> bool:
        category = await self.repository.get_by_id(item_id)
        if category is None:
            return False
        old_values = json.dumps(category_dto(category))
        await self.repository.delete(item_id)
        await self.audit_service.add("Category", item_id, "Deleted", old_values, None, changed_by)
        return True