from sqlalchemy import text

from src.core.cli.helpers import render_section, render_title
from src.core.config import database
from src.core.config.database import engine
from src.core.config.settings import settings


async def seed_database(args) -> None:
    from src.seed.seed import count_rows, seed_database as run_seed

    render_title(f"SEED ({settings.provider})")
    database.init_engine()
    try:
        async with database.AsyncSessionLocal() as session:
            await run_seed(session, with_users=not getattr(args, "skip_users", False))
            counts = await count_rows(session)
        render_section("Rows", [(label, str(value)) for label, value in counts.items()])
        render_section(
            "Done",
            [("Admin", "luis@mail.com / 123456"), ("Demo user", "user@mail.com / 123456")],
        )
    except Exception as error:
        render_section("Seed failed", [("Error", str(error))])
    finally:
        if engine is not None:
            await engine.dispose()


async def check_db(args) -> None:
    render_title(f"CHECK-DB ({settings.provider})")
    database.init_engine()
    if settings.is_mongodb:
        try:
            database.init_mongo()
            render_section("OK", [("MongoDB", settings.mongodb_db_name), ("URI", settings.mongodb_url)])
        except Exception as error:
            render_section("MongoDB check failed", [("Error", str(error))])
        return
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        render_section("OK", [("Provider", settings.provider), ("Database", settings.DB_DATABASE)])
    except Exception as error:
        render_section("Connection failed", [("Error", str(error))])
    finally:
        await engine.dispose()