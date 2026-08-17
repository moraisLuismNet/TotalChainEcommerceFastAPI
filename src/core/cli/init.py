import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from src.core.cli.helpers import render_section, render_title
from src.core.config import database
from src.core.config.database import Base, engine
from src.core.config.settings import settings

import src.domain.models  # noqa: F401  (registers all tables on Base.metadata)


def _admin_database() -> str:
    if settings.provider in ("PostgreSQL", "MySQL", "SqlServer"):
        return settings.INIT_ADMIN_DATABASE
    return settings.DB_DATABASE


def _bootstrap_url() -> str:
    provider = settings.provider
    admin_db = _admin_database() or "postgres"
    if provider == "PostgreSQL":
        return (
            f"postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}"
            f"@{settings.DB_HOST or 'localhost'}:{settings.db_port or '5432'}/{admin_db}"
        )
    if provider == "MySQL":
        return (
            f"mysql+aiomysql://{settings.DB_USER}:{settings.DB_PASSWORD}"
            f"@{settings.DB_HOST or 'localhost'}:{settings.db_port or '3306'}/{admin_db}"
        )
    if provider == "SqlServer":
        return (
            f"mssql+aioodbc://{settings.DB_USER}:{settings.DB_PASSWORD}"
            f"@{settings.DB_HOST or 'localhost'}:{settings.db_port or '1433'}/{admin_db}"
            f"?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes"
        )
    if provider == "SQLite":
        return settings.database_url
    raise ValueError(f"Unsupported provider for bootstrap: {provider}")


async def _ensure_database() -> None:
    provider = settings.provider
    if provider == "SQLite":
        return
    bootstrap = create_async_engine(_bootstrap_url(), isolation_level="AUTOCOMMIT")
    try:
        async with bootstrap.connect() as connection:
            if provider == "PostgreSQL":
                row = (
                    await connection.execute(
                        text("SELECT 1 FROM pg_database WHERE datname = :name"),
                        {"name": settings.DB_DATABASE},
                    )
                ).first()
                if row is None:
                    await connection.execute(
                        text(f'CREATE DATABASE "{settings.DB_DATABASE}"')
                    )
            elif provider == "MySQL":
                await connection.execute(
                    text(f"CREATE DATABASE IF NOT EXISTS `{settings.DB_DATABASE}`")
                )
            elif provider == "SqlServer":
                row = (
                    await connection.execute(
                        text("SELECT 1 FROM sys.databases WHERE name = :name"),
                        {"name": settings.DB_DATABASE},
                    )
                ).first()
                if row is None:
                    await connection.execute(
                        text(f"CREATE DATABASE [{settings.DB_DATABASE}]")
                    )
    finally:
        await bootstrap.dispose()


async def init_database(args) -> None:
    render_title(f"INIT-DB ({settings.provider})")
    try:
        await _ensure_database()
        render_section("Database ensured", [("Name", settings.DB_DATABASE)])
    except Exception as error:
        render_section("Bootstrap failed", [("Error", str(error))])
        return

    database.init_engine()
    try:
        async with engine.begin() as connection:
            if getattr(args, "drop", False):
                await connection.run_sync(Base.metadata.drop_all)
                await connection.run_sync(Base.metadata.create_all)
                action = "recreated"
            else:
                await connection.run_sync(Base.metadata.create_all)
                action = "created"
        render_section("Tables ready", [("Action", action)])
        render_section(
            "Done",
            [
                ("Provider", settings.provider),
                ("Database", settings.DB_DATABASE),
            ],
        )
    except Exception as error:
        render_section("Table creation failed", [("Error", str(error))])
        await engine.dispose()