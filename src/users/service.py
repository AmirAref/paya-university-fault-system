from src.core.security import get_password_hash
from src.users.exceptions import UserNotFoundError
from src.users.models import User, UserRole
from src.users.repository import UserRepository


class UserService:
    """Business logic layer for user lookup and seeding."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    async def get_user(self, user_id: int) -> User:
        user = await self._repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return user

    async def ensure_user(
        self,
        *,
        username: str,
        password: str,
        role: UserRole,
        display_name: str | None = None,
    ) -> User:
        existing = await self._repository.get_by_username(username)
        if existing is not None:
            return existing
        user = User(
            username=username,
            password_hash=get_password_hash(password),
            role=role,
            display_name=display_name,
        )
        return await self._repository.create(user)
