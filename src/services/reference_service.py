import json
from typing import Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.reference_repository import ReferenceRepository
from src.domain.repositories.sub_category_repository import SubCategoryRepository
from src.domain.repositories.base import make_row
from src.services.audit_log_service import AuditLogService


class ReferenceService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ReferenceRepository(db)
        self.audit_service = AuditLogService(db)

    async def create(self, data: dict, changed_by: str) -> Any:
        sub = await SubCategoryRepository(self.db).get_by_id(data["SubCategoryId"])
        if sub is None:
            raise ValueError(f"SubCategory with ID {data['SubCategoryId']} does not exist")
        item_id = data.get("Id") or await self.repository.generate_next_id()
        reference = await self.repository.create(
            {
                "Id": item_id,
                "Name": data["Name"],
                "Description": data.get("Description"),
                "SubCategoryId": data["SubCategoryId"],
                "IsActive": data.get("IsActive", True),
            }
        )
        await self.audit_service.add("Reference", item_id, "Added", None, json.dumps(reference_payload(reference)), changed_by)
        return reference

    async def get_all(self) -> List[Any]:
        return await self.repository.get_all_with_details()

    async def get_by_id(self, item_id: str) -> Optional[Any]:
        return await self.repository.get_by_id(item_id)

    async def get_by_sub_category_id(self, sub_category_id: str) -> List[Any]:
        refs = await self.repository.get_by_sub_category_id(sub_category_id)
        from src.domain.repositories.sub_category_repository import SubCategoryRepository

        sub = await SubCategoryRepository(self.db).get_by_id(sub_category_id)
        sub_name = sub.Name if sub else None
        return [
            make_row({
                "Id": r.Id, "Name": r.Name, "Description": r.Description,
                "SubCategoryId": r.SubCategoryId, "SubCategoryName": sub_name,
                "IsActive": r.IsActive, "CreatedAt": r.CreatedAt, "UpdatedAt": r.UpdatedAt,
                "ProductCount": await self.repository.get_product_count(r.Id),
            })
            for r in refs
        ]

    async def search_by_name(self, text: str) -> List[Any]:
        return await self.repository.search_by_name(text)

    async def get_sorted(self, ascending: bool = True) -> List[Any]:
        return await self.repository.get_sorted_by_name(ascending)

    async def update(self, item_id: str, data: dict, changed_by: str) -> Optional[Any]:
        reference = await self.repository.get_by_id(item_id)
        if reference is None:
            return None
        old_values = json.dumps(reference_payload(reference))
        await self.repository.update(
            item_id,
            {
                "Name": data.get("Name", reference.Name),
                "Description": data.get("Description", reference.Description),
                "SubCategoryId": data.get("SubCategoryId", reference.SubCategoryId),
                "IsActive": data.get("IsActive", reference.IsActive),
            },
        )
        await self.audit_service.add("Reference", item_id, "Modified", old_values, json.dumps(reference_payload(reference)), changed_by)
        return reference

    async def delete(self, item_id: str, changed_by: str) -> bool:
        reference = await self.repository.get_by_id(item_id)
        if reference is None:
            return False
        old_values = json.dumps(reference_payload(reference))
        await self.repository.delete(item_id)
        await self.audit_service.add("Reference", item_id, "Deleted", old_values, None, changed_by)
        return True


def reference_payload(reference: Any) -> dict:
    return {
        "Id": reference.Id,
        "Name": reference.Name,
        "Description": getattr(reference, "Description", None),
        "SubCategoryId": reference.SubCategoryId,
        "IsActive": reference.IsActive,
    }