from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.core.config.settings import settings

class Base(DeclarativeBase):
    pass


engine = None
AsyncSessionLocal = None

_mongo_client = None
_mongo_db = None


def _create_engine():
    return create_async_engine(
        settings.database_url,
        echo=settings.DEBUG,
        pool_pre_ping=True,
    )


def init_engine() -> None:
    global engine, AsyncSessionLocal
    if settings.is_mongodb:
        engine = None
        AsyncSessionLocal = None
        return
    engine = _create_engine()
    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


def init_mongo() -> None:
    global _mongo_client, _mongo_db
    if not settings.is_mongodb:
        return
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
    except ImportError as error:  # pragma: no cover
        raise ImportError(
            "MongoDB provider requires the 'motor' package. Install it via: pip install motor"
        ) from error
    _mongo_client = AsyncIOMotorClient(settings.mongodb_url)
    _mongo_db = _mongo_client[settings.mongodb_db_name]


def get_mongo_db():
    return _mongo_db


async def get_db() -> AsyncGenerator[Optional[AsyncSession], None]:
    if settings.is_mongodb:
        yield None
        return
    if AsyncSessionLocal is None:
        init_engine()
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


init_engine()