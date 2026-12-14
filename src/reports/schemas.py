from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from src.reports.enums import ActionCode, EquipmentType, Priority, ReportStatus


class FaultReportCreate(BaseModel):
    title: str = Field(examples=["چراغ کلاس ۱۰۲ روشن نمی‌شود"])
    description: str = Field(examples=["کلید برق کار نمی‌کند"])
    location_text: str = Field(examples=["ساختمان الف - کلاس ۱۰۲"])
    equipment_type: EquipmentType = Field(examples=[EquipmentType.LIGHTING])


class FaultReportPublic(BaseModel):
    id: int
    report_no: str = Field(examples=["R-100"])
    title: str
    description: str
    location_text: str
    equipment_type: EquipmentType
    status: ReportStatus
    priority: Priority | None
    reporter_id: int
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ReportHistoryPublic(BaseModel):
    id: int
    report_id: int
    action_code: ActionCode
    actor_id: int | None
    details: dict[str, Any] | None
    occurred_at: datetime

    model_config = ConfigDict(from_attributes=True)
