from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column

from src.core.database import Base
from src.reports.enums import ActionCode, EquipmentType, Priority, ReportStatus


class FaultReport(Base):
    __tablename__ = "fault_reports"
    __table_args__ = (
        UniqueConstraint("id", "reporter_id", name="uq_fault_reports_id_reporter"),
        CheckConstraint(
            "length(trim(title)) BETWEEN 1 AND 150",
            name="ck_fault_reports_title",
        ),
        CheckConstraint(
            "trim(description) <> ''",
            name="ck_fault_reports_description",
        ),
        CheckConstraint(
            "length(trim(location_text)) BETWEEN 1 AND 255",
            name="ck_fault_reports_location",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    report_no: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text)
    location_text: Mapped[str] = mapped_column(String(255))
    equipment_type: Mapped[EquipmentType] = mapped_column(
        SQLAlchemyEnum(EquipmentType, name="equipment_type", create_type=True),
        nullable=False,
    )
    reporter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[ReportStatus] = mapped_column(
        SQLAlchemyEnum(ReportStatus, name="report_status", create_type=True),
        nullable=False,
        default=ReportStatus.SUBMITTED,
        server_default=ReportStatus.SUBMITTED,
    )
    priority: Mapped[Priority | None] = mapped_column(
        SQLAlchemyEnum(Priority, name="priority", create_type=True),
        nullable=True,
        default=None,
    )
    closed_at: Mapped[datetime | None] = mapped_column(nullable=True, default=None)
    version: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[datetime] = mapped_column(
        init=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        init=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class ReportHistory(Base):
    __tablename__ = "report_history"

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    report_id: Mapped[int] = mapped_column(ForeignKey("fault_reports.id"), index=True)
    action_code: Mapped[ActionCode] = mapped_column(
        SQLAlchemyEnum(ActionCode, name="history_action_code", create_type=True),
        nullable=False,
    )
    actor_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
        default=None,
    )
    details: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        nullable=True,
        default=None,
    )
    occurred_at: Mapped[datetime] = mapped_column(
        init=False,
        server_default=func.now(),
    )
