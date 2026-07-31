from app.schemas.common import ApiModel


class PlaybackConfig(ApiModel):
    url: str
    protocol: str
    username: str | None = None
    password: str | None = None
    has_auth: bool

