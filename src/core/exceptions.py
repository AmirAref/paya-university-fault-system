from enum import StrEnum
from typing import Any


class ErrorCode(StrEnum):
    FORBIDDEN = "FORBIDDEN"
    REQUIRED_FIELD = "REQUIRED_FIELD"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    INACTIVE_USER = "INACTIVE_USER"
    INVALID_TOKEN = "INVALID_TOKEN"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    TITLE_TOO_LONG = "TITLE_TOO_LONG"
    LOCATION_TOO_LONG = "LOCATION_TOO_LONG"
    REPORT_NOT_FOUND = "REPORT_NOT_FOUND"


class AppError(Exception):
    """Base domain exception mapped to a structured HTTP error response."""

    def __init__(
        self,
        status_code: int,
        code: ErrorCode,
        detail: str,
        *,
        field: str | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.detail = detail
        self.field = field
        self.params = params
        self.headers = headers
        super().__init__(detail)


class InsufficientPrivilegesError(AppError):
    def __init__(
        self, detail: str = "The user does not have permission to perform this action"
    ) -> None:
        super().__init__(
            status_code=403,
            code=ErrorCode.FORBIDDEN,
            detail=detail,
        )


class RequiredFieldError(AppError):
    def __init__(self, field: str | None = None) -> None:
        super().__init__(
            status_code=422,
            code=ErrorCode.REQUIRED_FIELD,
            detail="This field is required",
            field=field,
        )
