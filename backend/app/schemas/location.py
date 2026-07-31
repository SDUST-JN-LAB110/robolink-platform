from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ApiModel


class LocationPush(BaseModel):
    device_id: int
    x: float
    y: float
    reported_at: datetime


class LocationOut(ApiModel):
    device_id: int
    device_name: str
    device_type: str
    x: float
    y: float
    reported_at: datetime

