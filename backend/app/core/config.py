from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "异构智能无人协同平台"
    database_url: str = "sqlite:///./robolink_dev.db"
    jwt_secret: str = "dev-jwt-secret"
    jwt_expire_minutes: int = 1440
    stream_encryption_key: str = "dev-stream-secret"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    ffmpeg_bin: str = "ffmpeg"
    upload_max_bytes: int = 5 * 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

