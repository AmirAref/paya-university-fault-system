from src.core.exceptions import AppError, ErrorCode


class InvalidCredentialsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=401,
            code=ErrorCode.INVALID_CREDENTIALS,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )


class InactiveUserError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=400,
            code=ErrorCode.INACTIVE_USER,
            detail="Inactive user",
        )


class CredentialsValidationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=401,
            code=ErrorCode.INVALID_TOKEN,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
