import pytest
from httpx import AsyncClient

from src.core.exceptions import ErrorCode
from src.users.models import User
from tests.conftest import TEST_PASSWORD


async def test_login_success_and_get_current_user(
    client: AsyncClient,
    seeded_users: dict[str, User],
) -> None:
    response = await client.post(
        "/login/access-token",
        data={"username": "student1", "password": TEST_PASSWORD},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)

    me_response = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "student1"
    assert me_response.json()["role"] == "STUDENT"


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("student1", "wrong-password"),
        ("unknown_user", TEST_PASSWORD),
    ],
)
async def test_login_invalid_credentials_does_not_leak_field(
    client: AsyncClient,
    seeded_users: dict[str, User],
    username: str,
    password: str,
) -> None:
    response = await client.post(
        "/login/access-token",
        data={"username": username, "password": password},
    )
    assert response.status_code == 401
    assert response.json() == {
        "code": ErrorCode.INVALID_CREDENTIALS,
        "detail": "Incorrect username or password",
    }


@pytest.mark.parametrize(
    ("username", "password", "expected_field"),
    [
        ("   ", TEST_PASSWORD, "username"),
        ("student1", "", "password"),
    ],
)
async def test_login_blank_fields_rejected(
    client: AsyncClient,
    seeded_users: dict[str, User],
    username: str,
    password: str,
    expected_field: str,
) -> None:
    response = await client.post(
        "/login/access-token",
        data={"username": username, "password": password},
    )
    assert response.status_code == 422
    assert response.json() == {
        "code": ErrorCode.REQUIRED_FIELD,
        "detail": "This field is required",
        "field": expected_field,
    }


async def test_protected_routes_require_token(client: AsyncClient) -> None:
    me_response = await client.get("/users/me")
    reports_response = await client.get("/reports/me")
    assert me_response.status_code == 401
    assert reports_response.status_code == 401
