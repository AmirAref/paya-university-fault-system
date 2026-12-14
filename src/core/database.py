from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Annotated, Any
from urllib.parse import quote_plus

from fastapi import Depends
from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncAttrs,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, MappedAsDataclass

from src.core.config import settings


class Base(AsyncAttrs, DeclarativeBase, MappedAsDataclass):
    pass


def _enable_sqlite_foreign_keys(dbapi_connection: Any, _: Any) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def build_database_url() -> str:
    if settings.database_type == "sqlite":
        location = settings.database_location or "data/paya.db"
        if location != ":memory:":
            Path(location).parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite+aiosqlite:///{location}"
    password = quote_plus(settings.database_password or "")
    return (
        f"postgresql+asyncpg://{settings.database_user}:{password}"
        f"@{settings.database_server}/{settings.database_db}"
    )


def build_engine(database_url: str) -> AsyncEngine:
    if database_url.startswith("sqlite"):
        async_engine = create_async_engine(url=database_url)
        event.listen(async_engine.sync_engine, "connect", _enable_sqlite_foreign_keys)
        return async_engine
    return create_async_engine(
        url=database_url,
        pool_size=10,
        max_overflow=20,
        pool_timeout=30,
    )


SQLALCHEMY_DATABASE_URL = build_database_url()
engine = build_engine(SQLALCHEMY_DATABASE_URL)

Session = async_sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession]:
    async with Session() as db:
        yield db


AsyncSessionDep = Annotated[AsyncSession, Depends(get_db)]
