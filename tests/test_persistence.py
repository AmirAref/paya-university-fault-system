from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.database import build_engine, get_db
from src.core.exceptions import ErrorCode
from src.core.init_db import create_tables
from src.main import app
from src.reports.models import FaultReport, ReportHistory
from src.users.models import User, UserRole
from src.users.repository import UserRepository
from src.users.service import UserService
from tests.conftest import TEST_PASSWORD, get_auth_headers


async def test_report_persists_across_engine_restart(tmp_path: Path) -> None:
    db_file = tmp_path / "persistent_paya.db"
    db_url = f"sqlite+aiosqlite:///{db_file}"

    # 1. First lifecycle: seed user and submit a report
    engine1 = build_engine(db_url)
    await create_tables(engine1)
    session_factory1 = async_sessionmaker(
        bind=engine1, autoflush=False, expire_on_commit=False
    )

    async def override_db_1() -> AsyncGenerator[AsyncSession]:
        async with session_factory1() as session:
            yield session

    async with session_factory1() as session:
        await UserService(UserRepository(session)).ensure_user(
            username="student1",
            password=TEST_PASSWORD,
            role=UserRole.STUDENT,
        )

    app.dependency_overrides[get_db] = override_db_1
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client1:
            headers = await get_auth_headers(client1, "student1")
            created = await client1.post(
                "/reports",
                json={
                    "title": "خرابی پروژکتور سالن ۱",
                    "description": "تصویر نمایش داده نمی‌شود",
                    "location_text": "ساختمان فنی - سالن ۱",
                    "equipment_type": "PROJECTOR",
                },
                headers=headers,
            )
            assert created.status_code == 201
            report_no = created.json()["report_no"]
    finally:
        app.dependency_overrides.clear()
        await engine1.dispose()

    # 2. Second lifecycle (simulating process restart on same SQLite file)
    engine2 = build_engine(db_url)
    session_factory2 = async_sessionmaker(
        bind=engine2, autoflush=False, expire_on_commit=False
    )

    async def override_db_2() -> AsyncGenerator[AsyncSession]:
        async with session_factory2() as session:
            yield session

    app.dependency_overrides[get_db] = override_db_2
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client2:
            headers2 = await get_auth_headers(client2, "student1")
            my_reports = await client2.get("/reports/me", headers=headers2)
            assert my_reports.status_code == 200
            items = my_reports.json()
            assert len(items) == 1
            assert items[0]["report_no"] == report_no
            assert items[0]["status"] == "SUBMITTED"

        async with session_factory2() as verify_session:
            db_report = await verify_session.scalar(
                select(FaultReport).where(FaultReport.report_no == report_no)
            )
            assert db_report is not None
            db_history = list(
                await verify_session.scalars(
                    select(ReportHistory).where(ReportHistory.report_id == db_report.id)
                )
            )
            assert len(db_history) == 1
            assert db_history[0].action_code == "REPORT_SUBMITTED"
    finally:
        app.dependency_overrides.clear()
        await engine2.dispose()


async def test_reporter_isolation_for_my_reports_and_detail(
    client: AsyncClient,
    seeded_users: dict[str, User],
) -> None:
    headers_s1 = await get_auth_headers(client, "student1")
    headers_s2 = await get_auth_headers(client, "student2")

    created = await client.post(
        "/reports",
        json={
            "title": "نشتی لوله آزمایشگاه",
            "description": "آب از زیر سینک چکه می‌کند",
            "location_text": "ساختمان علوم - آزمایشگاه ۲",
            "equipment_type": "PLUMBING",
        },
        headers=headers_s1,
    )
    assert created.status_code == 201
    report_no = created.json()["report_no"]

    s2_list = await client.get("/reports/me", headers=headers_s2)
    assert s2_list.status_code == 200
    assert s2_list.json() == []

    s2_detail = await client.get(f"/reports/{report_no}", headers=headers_s2)
    assert s2_detail.status_code == 403
    assert s2_detail.json()["code"] == ErrorCode.FORBIDDEN


async def test_report_history_append_only_triggers(
    client: AsyncClient,
    db_session: AsyncSession,
    seeded_users: dict[str, User],
) -> None:
    headers = await get_auth_headers(client, "student1")
    created = await client.post(
        "/reports",
        json={
            "title": "خرابی تهویه",
            "description": "باد گرم می‌زند",
            "location_text": "ساختمان الف - کلاس ۱۰۵",
            "equipment_type": "HVAC",
        },
        headers=headers,
    )
    assert created.status_code == 201
    report_id = created.json()["id"]

    with pytest.raises(SQLAlchemyError):
        await db_session.execute(
            update(ReportHistory)
            .where(ReportHistory.report_id == report_id)
            .values(details={"tampered": True})
        )
    await db_session.rollback()

    with pytest.raises(SQLAlchemyError):
        await db_session.execute(
            delete(ReportHistory).where(ReportHistory.report_id == report_id)
        )
    await db_session.rollback()
