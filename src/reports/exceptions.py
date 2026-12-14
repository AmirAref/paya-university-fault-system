from src.core.exceptions import AppError


class RequiredFieldError(AppError):
    def __init__(self, field_name: str | None = None) -> None:
        detail = "این فیلد الزامی است"
        if field_name:
            detail = f"{field_name}: این فیلد الزامی است"
        super().__init__(status_code=422, detail=detail)


class TitleTooLongError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=422,
            detail="حداکثر طول عنوان ۱۵۰ کاراکتر است",
        )


class LocationTooLongError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=422,
            detail="حداکثر طول محل خرابی ۲۵۵ کاراکتر است",
        )


class ReportNotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=404, detail="گزارش یافت نشد")
