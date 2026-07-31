from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.common import ApiModel, Severity


class AlertPush(BaseModel):
    event_name: str = Field(min_length=1, max_length=128)
    severity: Severity
    occurred_at: datetime
    reporting_device_id: int | None = None
    location_text: str | None = None
    raw_payload: dict[str, Any] | None = None


class AlertEventOut(ApiModel):
    id: int
    event_name: str
    severity: str
    occurred_at: datetime
    reporting_device_id: int | None = None
    reporting_device_name: str | None = None
    location_text: str | None = None


class AssignmentOut(ApiModel):
    event_id: int
    event_name: str
    assigned_device_id: int | None = None
    assigned_device_name: str | None = None
    assigned_device_type: str | None = None
    assignment_status: str
    assigned_at: datetime | None = None
    processed_at: datetime | None = None

