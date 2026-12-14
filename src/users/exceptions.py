from src.core.exceptions import AppError


class UserNotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=404, detail="کاربر یافت نشد")
