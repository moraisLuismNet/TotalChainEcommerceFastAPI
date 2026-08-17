import json
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories.product_repository import ProductRepository
from src.domain.repositories.stock_repository import StockRepository
from src.domain.schemas.mappers import product_dto
from src.services.audit_log_service import AuditLogService


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ProductRepository(db)
        self.stock_repository = StockRepository(db)
        self.audit_service = AuditLogService(db)

    async def create(self, data: dict, changed_by: str) -> Any:
        reference_id = data["ReferenceId"]
        if not await self.repository.reference_exists(reference_id):
            raise ValueError(f"Reference with ID {reference_id} does not exist")

        item_id = data.get("Id") or await self.repository.generate_next_id()
        product = await self.repository.create(
            {
                "Id": item_id,
                "Code": data["Code"],
                "Name": data["Name"],
                "Description": data.get("Description"),
                "ImageProduct": data.get("ImageProduct"),
                "ReferenceId": reference_id,
                "UnitPrice": data.get("UnitPrice", data.get("Price") or 0),
                "CostPrice": data.get("CostPrice", 0),
                "MinStock": data.get("MinStock", 5),
                "IsActive": data.get("IsActive", True),
            }
        )
        await self.db.flush()

        initial_stock = int(data.get("InitialStock") or 0)
        if initial_stock > 0:
            stock_id = await self.repository.generate_next_stock_id()
            await self.stock_repository.create(
                {
                    "Id": stock_id,
                    "ProductId": item_id,
                    "Quantity": initial_stock,
                    "Warehouse": "Main Warehouse",
                    "CreatedBy": "System",
                }
            )
            await self.db.flush()

        await self.audit_service.add(
            "Product", item_id, "Added", None, json.dumps(product_dto(product)), changed_by
        )
        return product

    async def get_all(self) -> List[Any]:
        return await self.repository.get_all_products()

    async def get_by_id(self, item_id: str) -> Optional[Any]:
        return await self.repository.get_by_id_async(item_id)

    async def get_plain_by_id(self, item_id: str) -> Optional[Any]:
        return await self.repository.get_plain_by_id(item_id)

    async def get_by_reference_id(self, reference_id: str) -> List[Any]:
        return await self.repository.get_by_reference_id(reference_id)

    async def search_by_name(self, text: str) -> List[Any]:
        return await self.repository.search_by_name(text)

    async def search_by_code(self, code: str) -> List[Any]:
        return await self.repository.search_by_code(code)

    async def get_sorted(self, ascending: bool = True) -> List[Any]:
        return await self.repository.get_sorted_by_name(ascending)

    async def update(self, item_id: str, data: dict, changed_by: str) -> Optional[Any]:
        product = await self.repository.get_plain_by_id(item_id)
        if product is None:
            return None
        old_values = json.dumps(product_dto(product))
        fields = ["Code", "Name", "Description", "ImageProduct", "ReferenceId", "UnitPrice", "CostPrice", "MinStock", "IsActive"]
        updates = {}
        for field in fields:
            value = data.get(field)
            if value is None:
                continue
            if field == "UnitPrice" and value is None and data.get("Price") is not None:
                value = data["Price"]
            updates[field] = value
        if data.get("InitialStock") is not None:
            difference = int(data["InitialStock"]) - await self.repository.get_pure_stock_total(item_id)
            if difference != 0:
                stock_id = await self.repository.generate_next_stock_id()
                await self.stock_repository.create(
                    {
                        "Id": stock_id,
                        "ProductId": item_id,
                        "Quantity": difference,
                        "Warehouse": "Main Warehouse",
                        "CreatedBy": "System",
                    }
                )
                await self.db.flush()
        if updates:
            await self.repository.update(item_id, updates)
        await self.audit_service.add(
            "Product", item_id, "Modified", old_values, json.dumps(product_dto(product)), changed_by
        )
        return product

    async def delete(self, item_id: str, changed_by: str) -> bool:
        product = await self.repository.get_plain_by_id(item_id)
        if product is None:
            return False
        old_values = json.dumps(product_dto(product))
        await self.repository.delete(item_id)
        await self.audit_service.add("Product", item_id, "Deleted", old_values, None, changed_by)
        return True

    async def update_stock(self, item_id: str, amount: int) -> Dict[str, Any]:
        product = await self.repository.get_plain_by_id(item_id)
        if product is None:
            raise ValueError(f"Product with ID {item_id} not found")
        current_total = await self.repository.get_pure_stock_total(item_id)
        new_stock = current_total + amount
        if new_stock < 0:
            raise ValueError("Insufficient stock available")
        if amount != 0:
            stock_id = await self.repository.generate_next_stock_id()
            await self.stock_repository.create(
                {
                    "Id": stock_id,
                    "ProductId": item_id,
                    "Quantity": amount,
                    "Warehouse": "Main Warehouse",
                    "CreatedBy": "System",
                }
            )
            await self.db.flush()
        return {"newStock": new_stock, "product": product}