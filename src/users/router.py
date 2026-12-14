from fastapi import APIRouter

from src.auth.dependencies import CurrentUser
from src.users.models import User
from src.users.schemas import UserPublic

router = APIRouter(tags=["users"], prefix="/users")


@router.get("/me", response_model=UserPublic)
async def get_user_me(current_user: CurrentUser) -> User:
    """Get the currently authenticated user's profile."""
    return current_user
