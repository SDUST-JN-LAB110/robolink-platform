from datetime import datetime
from enum import StrEnum
from ipaddress import IPv4Address
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Role(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class DeviceType(StrEnum):
    DOG = "DOG"
    DRONE = "DRONE"
    HUMANOID = "HUMANOID"
    AUTO_CAR = "AUTO_CAR"


class StreamType(StrEnum):
    RGB = "RGB"
    INFRARED = "INFRARED"
    DEPTH = "DEPTH"
    RADAR = "RADAR"


class ProtocolType(StrEnum):
    HTTP = "HTTP"
    WEBRTC = "WEBRTC"


class Severity(StrEnum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class QueueStatus(StrEnum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    ASSIGNED = "ASSIGNED"
    FAILED = "FAILED"


class AssignmentStatus(StrEnum):
    UNASSIGNED = "UNASSIGNED"
    ASSIGNED = "ASSIGNED"
    PROCESSING = "PROCESSING"
    DONE = "DONE"
    FAILED = "FAILED"


def normalize_optional(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


class ApiModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PageResult(ApiModel):
    items: list[Any]
    total: int
    page: int = 1
    page_size: int = 20


class IPv4Mixin(BaseModel):
    device_ip: str

    @field_validator("device_ip")
    @classmethod
    def validate_ipv4(cls, value: str) -> str:
        IPv4Address(value)
        return value


class TimeMixin(ApiModel):
    created_at: datetime | None = None
    updated_at: datetime | None = None

