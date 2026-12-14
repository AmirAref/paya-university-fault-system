from pydantic import BaseModel, ConfigDict, Field

from src.users.models import UserRole


class UserPublic(BaseModel):
    id: int = Field(examples=[1])
    username: str = Field(examples=["student1"])
    display_name: str | None = Field(default=None, examples=["دانشجوی نمونه"])
    role: UserRole = Field(examples=[UserRole.STUDENT])
    is_active: bool = Field(examples=[True])

    model_config = ConfigDict(from_attributes=True)
