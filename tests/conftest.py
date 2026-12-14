from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)

from src.core.database import build_engine, get_db
from src.core.init_db import create_tables
from src.core.security import get_password_hash
from src.main import app
from src.users.models import User, UserRole
from src.users.repository import UserRepository

TEST_PASSWORD = "PayaPassword123!"
_TEST_PASSWORD_HASH = get_password_hash(TEST_PASSWORD)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_paya.db"


@pytest.fixture
async def async_engine(db_path: Path) -> AsyncGenerator[AsyncEngine]:
    test_engine = build_engine(f"sqlite+aiosqlite:///{db_path}")
    await create_tables(test_engine)
    try:
        yield test_engine
    finally:
        await test_engine.dispose()


@pytest.fixture
def session_factory(
    async_engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=async_engine,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest.fixture
async def db_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession]:
    async with session_factory() as session:
        yield session


@pytest.fixture
async def client(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncClient]:
    async def override_get_db() -> AsyncGenerator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as async_client:
            yield async_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
async def seeded_users(db_session: AsyncSession) -> dict[str, User]:
    repo = UserRepository(db_session)
    specs = (
        ("student1", UserRole.STUDENT, "دانشجوی یک"),
        ("student2", UserRole.STUDENT, "دانشجوی دو"),
        ("prof1", UserRole.PROFESSOR, "استاد نمونه"),
        ("staff1", UserRole.FACILITIES_STAFF, "کارمند تأسیسات"),
        ("tech1", UserRole.TECHNICIAN, "تعمیرکار"),
        ("manager1", UserRole.MANAGER, "مدیر"),
    )
    users: dict[str, User] = {}
    for username, role, display_name in specs:
        users[username] = await repo.create(
            User(
                username=username,
                password_hash=_TEST_PASSWORD_HASH,
                role=role,
                display_name=display_name,
            )
        )
    return users


async def get_auth_headers(client: AsyncClient, username: str) -> dict[str, str]:
    response = await client.post(
        "/login/access-token",
        data={"username": username, "password": TEST_PASSWORD},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
