import json
from typing import Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models import Category
from src.domain.repositories.base import unscoped_get_next_prefixed_id
from src.domain.repositories.sub_category_repository import SubCategoryRepository
from src.domain.repositories.base import make_row
from src.services.audit_log_service import AuditLogService


class SubCategoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = SubCategoryRepository(db)
        self.audit_service = AuditLogService(db)

    async def create(self, data: dict, changed_by: str) -> Any:
        from src.domain.repositories.category_repository import CategoryRepository

        category = await CategoryRepository(self.db).get_by_id(data["CategoryId"])
        if category is None:
            raise ValueError(f"Category with ID {data['CategoryId']} does not exist")
        item_id = data.get("Id") or await self.repository.generate_next_id()
        sub = await self.repository.create(
            {
                "Id": item_id,
                "Name": data["Name"],
                "Description": data.get("Description"),
                "CategoryId": data["CategoryId"],
                "IsActive": data.get("IsActive", True),
            }
        )
        await self.audit_service.add("SubCategory", item_id, "Added", None, json.dumps(sub_payload(sub)), changed_by)
        return sub

    async def get_all(self) -> List[Any]:
        return await self.repository.get_all_with_details()

    async def get_by_id(self, item_id: str) -> Optional[Any]:
        return await self.repository.get_by_id(item_id)

    async def get_by_category_id(self, category_id: str) -> List[Any]:
        subs = await self.repository.get_by_category_id(category_id)
        return [
            make_row({
                "Id": s.Id, "Name": s.Name, "Description": s.Description, "CategoryId": s.CategoryId,
                "IsActive": s.IsActive, "CategoryName": None, "CreatedAt": s.CreatedAt, "UpdatedAt": s.UpdatedAt,
                "ReferenceCount": await self.repository.get_reference_count(s.Id),
            })
            for s in subs
        ]

    async def search_by_name(self, text: str) -> List[Any]:
        return await self.repository.search_by_name(text)

    async def get_sorted(self, ascending: bool = True) -> List[Any]:
        return await self.repository.get_sorted_by_name(ascending)

    async def update(self, item_id: str, data: dict, changed_by: str) -> Optional[Any]:
        sub = await self.repository.get_by_id(item_id)
        if sub is None:
            return None
        old_values = json.dumps(sub_payload(sub))
        await self.repository.update(
            item_id,
            {
                "Name": data.get("Name", sub.Name),
                "Description": data.get("Description", sub.Description),
                "CategoryId": data.get("CategoryId", sub.CategoryId),
                "IsActive": data.get("IsActive", sub.IsActive),
            },
        )
        await self.audit_service.add("SubCategory", item_id, "Modified", old_values, json.dumps(sub_payload(sub)), changed_by)
        return sub

    async def delete(self, item_id: str, changed_by: str) -> bool:
        sub = await self.repository.get_by_id(item_id)
        if sub is None:
            return False
        old_values = json.dumps(sub_payload(sub))
        await self.repository.delete(item_id)
        await self.audit_service.add("SubCategory", item_id, "Deleted", old_values, None, changed_by)
        return True


def sub_payload(sub: Any) -> dict:
    return {
        "Id": sub.Id,
        "Name": sub.Name,
        "Description": getattr(sub, "Description", None),
        "CategoryId": sub.CategoryId,
        "IsActive": sub.IsActive,
    }