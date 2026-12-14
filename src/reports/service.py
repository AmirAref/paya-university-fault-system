from src.core.exceptions import InsufficientPrivilegesError, RequiredFieldError
from src.reports.enums import ActionCode, ReportStatus
from src.reports.exceptions import (
    LocationTooLongError,
    ReportNotFoundError,
    TitleTooLongError,
)
from src.reports.models import FaultReport, ReportHistory
from src.reports.repository import FaultReportRepository
from src.reports.schemas import FaultReportCreate
from src.users.models import User, UserRole

REPORTER_ROLES = frozenset({UserRole.STUDENT, UserRole.PROFESSOR})
STAFF_VIEW_ROLES = frozenset({UserRole.FACILITIES_STAFF, UserRole.MANAGER})
MAX_TITLE_LENGTH = 150
MAX_LOCATION_LENGTH = 255


class FaultReportService:
    """Business logic layer for fault report submission and reporter tracking."""

    def __init__(self, repository: FaultReportRepository) -> None:
        self._repository = repository

    async def create_report(
        self,
        reporter: User,
        payload: FaultReportCreate,
    ) -> FaultReport:
        if reporter.role not in REPORTER_ROLES:
            raise InsufficientPrivilegesError()

        title = payload.title.strip()
        description = payload.description.strip()
        location_text = payload.location_text.strip()

        if not title:
            raise RequiredFieldError(field="title")
        if not description:
            raise RequiredFieldError(field="description")
        if not location_text:
            raise RequiredFieldError(field="location_text")
        if len(title) > MAX_TITLE_LENGTH:
            raise TitleTooLongError(MAX_TITLE_LENGTH)
        if len(location_text) > MAX_LOCATION_LENGTH:
            raise LocationTooLongError(MAX_LOCATION_LENGTH)

        report_no = await self._repository.next_report_no()
        report = FaultReport(
            report_no=report_no,
            title=title,
            description=description,
            location_text=location_text,
            equipment_type=payload.equipment_type,
            reporter_id=reporter.id,
            status=ReportStatus.SUBMITTED,
        )
        return await self._repository.create_with_history(
            report=report,
            history_factory=lambda report_id: ReportHistory(
                report_id=report_id,
                action_code=ActionCode.REPORT_SUBMITTED,
                actor_id=reporter.id,
                details={"report_no": report_no, "status": ReportStatus.SUBMITTED},
            ),
        )

    async def list_my_reports(
        self,
        reporter: User,
        skip: int = 0,
        limit: int = 20,
    ) -> list[FaultReport]:
        if reporter.role not in REPORTER_ROLES:
            raise InsufficientPrivilegesError()
        return await self._repository.list_by_reporter(
            reporter_id=reporter.id,
            skip=skip,
            limit=limit,
        )

    async def get_report_by_no(self, user: User, report_no: str) -> FaultReport:
        report = await self._repository.get_by_report_no(report_no)
        if report is None:
            raise ReportNotFoundError()
        if user.role in STAFF_VIEW_ROLES or report.reporter_id == user.id:
            return report
        raise InsufficientPrivilegesError()
