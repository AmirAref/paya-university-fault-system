import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import ErrorCode
from src.reports.models import FaultReport, ReportHistory
from src.users.models import User
from tests.conftest import get_auth_headers


@pytest.mark.parametrize("username", ["student1", "prof1"])
async def test_submit_fault_report_valid(
    client: AsyncClient,
    db_session: AsyncSession,
    seeded_users: dict[str, User],
    username: str,
) -> None:
    headers = await get_auth_headers(client, username)
    payload = {
        "title": "چراغ کلاس ۱۰۲ روشن نمی‌شود",
        "description": "کلید برق کار نمی‌کند",
        "location_text": "ساختمان الف - کلاس ۱۰۲",
        "equipment_type": "LIGHTING",
    }

    response = await client.post("/reports", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["report_no"] == "R-100"
    assert data["status"] == "SUBMITTED"
    assert data["title"] == payload["title"]
    assert data["equipment_type"] == "LIGHTING"

    history_rows = list(
        await db_session.scalars(
            select(ReportHistory).where(ReportHistory.report_id == data["id"])
        )
    )
    assert len(history_rows) == 1
    assert history_rows[0].action_code == "REPORT_SUBMITTED"
    assert history_rows[0].actor_id == seeded_users[username].id


async def test_submit_fault_report_title_150_chars_boundary_accepted(
    client: AsyncClient,
    seeded_users: dict[str, User],
) -> None:
    headers = await get_auth_headers(client, "student1")
    title_150 = "خ" * 150
    response = await client.post(
        "/reports",
        json={
            "title": title_150,
            "description": "توضیحات معتبر",
            "location_text": "ساختمان ب - کلاس ۲۰۱",
            "equipment_type": "PROJECTOR",
        },
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json()["title"] == title_150


async def test_submit_fault_report_title_151_chars_rejected(
    client: AsyncClient,
    db_session: AsyncSession,
    seeded_users: dict[str, User],
) -> None:
    headers = await get_auth_headers(client, "student1")
    response = await client.post(
        "/reports",
        json={
            "title": "خ" * 151,
            "description": "توضیحات معتبر",
            "location_text": "ساختمان ب - کلاس ۲۰۱",
            "equipment_type": "PROJECTOR",
        },
        headers=headers,
    )
    assert response.status_code == 422
    assert response.json() == {
        "code": ErrorCode.TITLE_TOO_LONG,
        "detail": "Title must be at most 150 characters",
        "field": "title",
        "params": {"max_length": 150},
    }

    saved = list(await db_session.scalars(select(FaultReport)))
    assert saved == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", ""),
        ("title", "   "),
        ("description", ""),
        ("description", "   "),
        ("location_text", ""),
        ("location_text", "   "),
    ],
)
async def test_submit_fault_report_blank_fields_rejected(
    client: AsyncClient,
    db_session: AsyncSession,
    seeded_users: dict[str, User],
    field: str,
    value: str,
) -> None:
    headers = await get_auth_headers(client, "student1")
    payload = {
        "title": "عنوان معتبر",
        "description": "توضیحات معتبر",
        "location_text": "ساختمان الف - کلاس ۱۰۱",
        "equipment_type": "PLUMBING",
    }
    payload[field] = value

    response = await client.post("/reports", json=payload, headers=headers)
    assert response.status_code == 422
    assert response.json() == {
        "code": ErrorCode.REQUIRED_FIELD,
        "detail": "This field is required",
        "field": field,
    }

    saved = list(await db_session.scalars(select(FaultReport)))
    assert saved == []


async def test_submit_fault_report_invalid_equipment_type_rejected(
    client: AsyncClient,
    db_session: AsyncSession,
    seeded_users: dict[str, User],
) -> None:
    headers = await get_auth_headers(client, "student1")
    response = await client.post(
        "/reports",
        json={
            "title": "عنوان معتبر",
            "description": "توضیحات معتبر",
            "location_text": "ساختمان الف - کلاس ۱۰۱",
            "equipment_type": "UNKNOWN_TYPE",
        },
        headers=headers,
    )
    assert response.status_code == 422
    assert response.json()["code"] == ErrorCode.VALIDATION_ERROR
    saved = list(await db_session.scalars(select(FaultReport)))
    assert saved == []


@pytest.mark.parametrize("username", ["tech1", "staff1", "manager1"])
async def test_submit_fault_report_forbidden_for_non_reporters(
    client: AsyncClient,
    seeded_users: dict[str, User],
    username: str,
) -> None:
    headers = await get_auth_headers(client, username)
    response = await client.post(
        "/reports",
        json={
            "title": "عنوان معتبر",
            "description": "توضیحات معتبر",
            "location_text": "ساختمان الف - کلاس ۱۰۱",
            "equipment_type": "HVAC",
        },
        headers=headers,
    )
    assert response.status_code == 403
    assert response.json()["code"] == ErrorCode.FORBIDDEN
