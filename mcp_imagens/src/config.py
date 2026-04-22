"""Settings and configuration loaded from environment variables."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for the mcp_imagens server.

    Values are loaded from environment variables (typically via .env file).
    See .env.example for the full list.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # fal.ai
    fal_key: str
    fal_model: str = "fal-ai/flux/dev"
    fal_timeout_seconds: int = 90

    # Cloudflare R2
    r2_account_id: str
    r2_access_key_id: str
    r2_secret_access_key: str
    r2_bucket: str
    r2_endpoint: str
    r2_public_url: str
    r2_upload_timeout_seconds: int = 60

    # Database
    sqlite_path: Path

    # Limits
    max_images_per_request: int = Field(default=10, ge=1, le=20)
    max_images_per_user_per_day: int = 50

    # Logging
    log_level: str = "INFO"
    log_file: Path | None = None


settings = Settings()  # type: ignore[call-arg]
