from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.auth.dependencies import CurrentUser, require_roles
from src.reports.dependencies import ReportServiceDep
from src.reports.models import FaultReport
from src.reports.schemas import FaultReportCreate, FaultReportPublic
from src.users.models import User, UserRole

router = APIRouter(tags=["reports"], prefix="/reports")

ReporterUser = Annotated[
    User,
    Depends(require_roles(UserRole.STUDENT, UserRole.PROFESSOR)),
]


@router.post(
    "",
    response_model=FaultReportPublic,
    status_code=status.HTTP_201_CREATED,
)
async def create_fault_report(
    reporter: ReporterUser,
    report_service: ReportServiceDep,
    payload: FaultReportCreate,
) -> FaultReport:
    """Submit a new fault report (US-01 / US-02)."""
    return await report_service.create_report(reporter=reporter, payload=payload)


@router.get("/me", response_model=list[FaultReportPublic])
async def list_my_reports(
    reporter: ReporterUser,
    report_service: ReportServiceDep,
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
) -> list[FaultReport]:
    """List fault reports submitted by the current reporter (US-03)."""
    return await report_service.list_my_reports(
        reporter=reporter,
        skip=skip,
        limit=limit,
    )


@router.get("/{report_no}", response_model=FaultReportPublic)
async def get_fault_report(
    report_no: str,
    current_user: CurrentUser,
    report_service: ReportServiceDep,
) -> FaultReport:
    """Get a single fault report by its display number, enforcing role/owner access."""
    return await report_service.get_report_by_no(
        user=current_user,
        report_no=report_no,
    )
