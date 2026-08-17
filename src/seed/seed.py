from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config.settings import settings
from src.domain.models.cart import Cart
from src.domain.models.category import Category
from src.domain.models.product import Product
from src.domain.models.reference import Reference
from src.domain.models.stock import Stock
from src.domain.models.sub_category import SubCategory
from src.domain.models.user import User
from src.domain.repositories.cart_repository import CartRepository
from src.domain.repositories.category_repository import CategoryRepository
from src.domain.repositories.product_repository import ProductRepository
from src.domain.repositories.reference_repository import ReferenceRepository
from src.domain.repositories.stock_repository import StockRepository
from src.domain.repositories.sub_category_repository import SubCategoryRepository
from src.domain.repositories.user_repository import UserRepository
from src.seed import data
from src.services.hash_service import HashService

hash_service = HashService()


async def _seed_bulk(db: AsyncSession, model: type, repository_class: type, payloads: list[dict], id_col: str) -> None:
    repository = repository_class(db)
    for payload in payloads:
        existing = await repository.get_by_id(payload[id_col])
        if existing is None:
            await repository.create(payload)


async def _seed_user(db: AsyncSession, user_payload: dict) -> User:
    repository = UserRepository(db)
    existing = await repository.get_by_email(user_payload["Email"])
    if existing is not None:
        return existing
    hashed, salt = hash_service.hash(user_payload["Password"])
    user = await repository.create(
        {
            "Email": user_payload["Email"],
            "Name": user_payload["Name"],
            "Password": hashed,
            "Salt": salt,
            "Role": user_payload["Role"],
            "Address": user_payload.get("Address", ""),
            "PhoneNumber": user_payload.get("PhoneNumber", ""),
            "CartId": 0,
        }
    )
    cart_repository = CartRepository(db)
    cart = await cart_repository.create(
        {
            "UserEmail": user_payload["Email"],
            "TotalPrice": 0,
            "Enabled": True,
        }
    )
    await db.flush()
    cart_id = getattr(cart, "IdCart", None) or getattr(cart, "Id", None)
    user.CartId = cart_id
    await db.flush()
    return user


async def seed_database(db: AsyncSession, with_users: bool = True) -> None:
    await _seed_bulk(db, Category, CategoryRepository, data.CATEGORIES, "Id")
    await _seed_bulk(db, SubCategory, SubCategoryRepository, data.SUB_CATEGORIES, "Id")
    await _seed_bulk(db, Reference, ReferenceRepository, data.REFERENCES, "Id")
    await _seed_bulk(db, Product, ProductRepository, data.PRODUCTS, "Id")
    await _seed_bulk(db, Stock, StockRepository, data.STOCKS, "Id")

    if with_users:
        admin_payload = dict(data.ADMIN_USER)
        if settings.ADMIN_DEFAULT_PASSWORD:
            admin_payload["Password"] = settings.ADMIN_DEFAULT_PASSWORD
        await _seed_user(db, admin_payload)
        await _seed_user(db, data.DEMO_USER)

    await db.commit()


def lookup_existing_products(path: Optional[str]) -> list[dict]:
    return []


async def count_rows(db: AsyncSession) -> dict[str, int]:
    counts: dict[str, int] = {}
    for model, label in [
        (Category, "categories"),
        (SubCategory, "subcategories"),
        (Reference, "references"),
        (Product, "products"),
        (Stock, "stocks"),
        (User, "users"),
        (Cart, "carts"),
    ]:
        result = await db.execute(select(model))
        counts[label] = len(result.scalars().all())
    return counts