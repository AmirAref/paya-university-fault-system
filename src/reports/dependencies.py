from typing import Annotated

from fastapi import Depends

from src.core.database import AsyncSessionDep
from src.reports.repository import FaultReportRepository
from src.reports.service import FaultReportService


def get_report_service(db: AsyncSessionDep) -> FaultReportService:
    return FaultReportService(repository=FaultReportRepository(db))


ReportServiceDep = Annotated[FaultReportService, Depends(get_report_service)]
