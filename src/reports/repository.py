from collections.abc import Callable

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.reports.models import FaultReport, ReportHistory


class FaultReportRepository:
    """Data access layer for FaultReport and append-only ReportHistory."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def next_report_no(self) -> str:
        stmt = select(func.coalesce(func.max(FaultReport.id), 0))
        max_id = await self._db.scalar(stmt) or 0
        return f"R-{100 + max_id}"

    async def create_with_history(
        self,
        report: FaultReport,
        history_factory: Callable[[int], ReportHistory],
    ) -> FaultReport:
        self._db.add(report)
        await self._db.flush()
        self._db.add(history_factory(report.id))
        await self._db.commit()
        await self._db.refresh(report)
        return report

    async def list_by_reporter(
        self,
        reporter_id: int,
        skip: int = 0,
        limit: int = 20,
    ) -> list[FaultReport]:
        stmt = (
            select(FaultReport)
            .where(FaultReport.reporter_id == reporter_id)
            .order_by(FaultReport.created_at.desc(), FaultReport.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(await self._db.scalars(stmt))

    async def get_by_report_no(self, report_no: str) -> FaultReport | None:
        stmt = select(FaultReport).where(FaultReport.report_no == report_no)
        return await self._db.scalar(stmt)

    async def list_history(self, report_id: int) -> list[ReportHistory]:
        stmt = (
            select(ReportHistory)
            .where(ReportHistory.report_id == report_id)
            .order_by(ReportHistory.occurred_at.asc(), ReportHistory.id.asc())
        )
        return list(await self._db.scalars(stmt))
