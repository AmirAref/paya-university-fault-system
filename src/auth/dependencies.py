from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError

from src.auth.exceptions import CredentialsValidationError, InactiveUserError
from src.auth.schemas import TokenPayload
from src.auth.service import AuthService
from src.core.database import AsyncSessionDep
from src.core.exceptions import InsufficientPrivilegesError
from src.core.security import decode_access_token
from src.users.models import User, UserRole
from src.users.repository import UserRepository

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/login/access-token")

TokenDep = Annotated[str, Depends(oauth2_schema)]


def get_auth_service(db: AsyncSessionDep) -> AuthService:
    return AuthService(user_repository=UserRepository(db))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(db: AsyncSessionDep, token: TokenDep) -> User:
    try:
        payload = decode_access_token(token)
        token_data = TokenPayload(**payload)
        user_id = int(token_data.sub)
    except (InvalidTokenError, ValidationError, ValueError):
        raise CredentialsValidationError()

    user = await UserRepository(db).get_by_id(user_id)
    if user is None:
        raise CredentialsValidationError()
    if not user.is_active:
        raise InactiveUserError()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed_roles: UserRole) -> Callable[[CurrentUser], User]:
    """Build a FastAPI dependency enforcing that the caller holds one of allowed_roles."""

    def dependency(current_user: CurrentUser) -> User:
        if current_user.role not in allowed_roles:
            raise InsufficientPrivilegesError()
        return current_user

    return dependency
