from src.core.exceptions import AppError, ErrorCode


class UserNotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=404,
            code=ErrorCode.USER_NOT_FOUND,
            detail="User not found",
        )
