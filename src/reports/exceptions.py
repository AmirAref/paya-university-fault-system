from src.core.exceptions import AppError, ErrorCode


class TitleTooLongError(AppError):
    def __init__(self, max_length: int = 150) -> None:
        super().__init__(
            status_code=422,
            code=ErrorCode.TITLE_TOO_LONG,
            detail=f"Title must be at most {max_length} characters",
            field="title",
            params={"max_length": max_length},
        )


class LocationTooLongError(AppError):
    def __init__(self, max_length: int = 255) -> None:
        super().__init__(
            status_code=422,
            code=ErrorCode.LOCATION_TOO_LONG,
            detail=f"Location must be at most {max_length} characters",
            field="location_text",
            params={"max_length": max_length},
        )


class ReportNotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=404,
            code=ErrorCode.REPORT_NOT_FOUND,
            detail="Fault report not found",
        )
