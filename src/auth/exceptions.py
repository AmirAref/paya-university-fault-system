from src.core.exceptions import AppError


class InvalidCredentialsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=401,
            detail="نام کاربری یا رمز عبور اشتباه است",
            headers={"WWW-Authenticate": "Bearer"},
        )


class MissingLoginFieldError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=422, detail="این فیلد الزامی است")


class InactiveUserError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="حساب کاربری غیرفعال است")


class CredentialsValidationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=401,
            detail="اعتبارسنجی نشست انجام نشد",
            headers={"WWW-Authenticate": "Bearer"},
        )
