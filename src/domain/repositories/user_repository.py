from typing import Optional

from sqlalchemy import select

from src.domain.models import User
from src.domain.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    model = User
    pk_attr = "Email"

    async def get_by_email(self, email: str) -> Optional[User]:
        return await self.db.get(User, email)

    async def find_by_email(self, email: str) -> Optional[User]:
        return await self.db.get(User, email)

    async def get_all(self):
        statement = select(User).order_by(User.Email.asc())
        return list((await self.db.execute(statement)).scalars().unique().all())

    async def email_exists(self, email: str) -> bool:
        user = await self.db.get(User, email)
        return user is not None