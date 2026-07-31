from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ApiModel, normalize_optional


class MonitorChannelCreate(BaseModel):
    monitor_name: str = Field(min_length=1, max_length=128)
    webrtc_url: str = Field(min_length=1, max_length=512)
    username: str | None = None
    password: str | None = None
    tags: list[str] | None = None

    @field_validator("username", "password")
    @classmethod
    def empty_to_none(cls, value: str | None) -> str | None:
        return normalize_optional(value)


class MonitorChannelUpdate(MonitorChannelCreate):
    clear_password: bool = False


class MonitorChannelOut(ApiModel):
    id: int
    monitor_name: str
    webrtc_url: str
    tags: list[str] | None = None
    has_username: bool
    has_password: bool
    username_status: str
    password_status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ImportConfirmRequest(BaseModel):
    preview_token: str
    duplicate_strategy: str = Field(pattern="^(overwrite|skip|cancel)$")

