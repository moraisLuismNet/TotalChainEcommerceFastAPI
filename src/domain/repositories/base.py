import re
from typing import Any, Dict, List, Optional, Type

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

from src.core.config.database import Base


def make_row(values: Dict[str, Any]):
    return type("Row", (), values)()


async def unscoped_get_next_prefixed_id(
    session: AsyncSession, model: Type[DeclarativeBase], pk_col: str, prefix: str
) -> str:
    rows = (await session.execute(select(getattr(model, pk_col)))).scalars().all()
    max_num = 0
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    for value in rows:
        match = pattern.match(str(value))
        if match:
            max_num = max(max_num, int(match.group(1)))
    return f"{prefix}{max_num + 1}"


class BaseRepository:
    model: Optional[Type[DeclarativeBase]] = None
    pk_attr: str = "Id"

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, item_id: Any, options: Optional[Any] = None) -> Optional[Any]:
        result = await self.db.get(self.model, item_id)
        return result

    async def get_all(self, options: Optional[Any] = None) -> List[Any]:
        statement = select(self.model)
        if options is not None:
            statement = options
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def count(self, options: Optional[Any] = None) -> int:
        if options is None:
            statement = select(func.count()).select_from(self.model)
        else:
            statement = options
        result = await self.db.execute(statement)
        return result.scalar() or 0

    async def find_all(self, statement: Any) -> List[Any]:
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def find_one(self, statement: Any) -> Optional[Any]:
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def create(self, data: Dict[str, Any]) -> Any:
        instance = self.model(**data)
        self.db.add(instance)
        await self.db.flush()
        return instance

    async def update(self, item_id: Any, data: Dict[str, Any], options: Optional[Any] = None) -> Optional[Any]:
        instance = await self.get_by_id(item_id)
        if instance is None:
            return None
        for key, value in data.items():
            if value is not None or key in ("IsActive", "Status", "ErrorMessage"):
                setattr(instance, key, value)
        await self.db.flush()
        return instance

    async def delete(self, item_id: Any) -> bool:
        instance = await self.get_by_id(item_id)
        if instance is None:
            return False
        await self.db.delete(instance)
        await self.db.flush()
        return True

    async def exists(self, item_id: Any) -> bool:
        statement = (
            select(func.count())
            .select_from(self.model)
            .where(getattr(self.model, self.pk_attr) == item_id)
        )
        result = await self.db.execute(statement)
        return (result.scalar() or 0) > 0