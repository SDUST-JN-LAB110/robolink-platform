from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ApiModel, DeviceType, IPv4Mixin, ProtocolType, StreamType, normalize_optional


class DeviceStreamBase(BaseModel):
    stream_type: StreamType
    url_template: str = Field(min_length=1, max_length=512)
    protocol: ProtocolType
    username: str | None = None
    password: str | None = None

    @field_validator("username", "password")
    @classmethod
    def empty_to_none(cls, value: str | None) -> str | None:
        return normalize_optional(value)


class DeviceStreamUpdate(DeviceStreamBase):
    id: int | None = None
    clear_password: bool = False


class DeviceCreate(IPv4Mixin):
    device_name: str = Field(min_length=1, max_length=128)
    device_type: DeviceType
    streams: list[DeviceStreamBase] = []


class DeviceUpdate(IPv4Mixin):
    device_name: str = Field(min_length=1, max_length=128)
    device_type: DeviceType
    streams: list[DeviceStreamUpdate] = []


class DeviceOut(ApiModel):
    id: int
    device_name: str
    device_type: str
    device_ip: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    stream_count: int = 0


class DeviceStreamOut(ApiModel):
    id: int
    device_id: int
    stream_type: str
    url_template: str
    resolved_url: str
    protocol: str
    has_username: bool
    has_password: bool
    password_status: str
    username_status: str


class DeviceDetail(DeviceOut):
    streams: list[DeviceStreamOut] = []

class BatchDeleteRequest(BaseModel):
    ids: list[int]
    current_password: str | None = None

