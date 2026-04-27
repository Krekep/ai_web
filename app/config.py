from functools import lru_cache

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Main app settings declaration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    POSTGRES_USER: str = Field(description="PostgreSQL username.")
    POSTGRES_PASSWORD: str = Field(description="PostgreSQL password.")
    POSTGRES_DB: str = Field(description="PostgreSQL database name.")
    POSTGRES_HOST: str = Field(default="postgres", description="PostgreSQL host.")
    POSTGRES_PORT: int = Field(default=5432, description="PostgreSQL port.")

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    APP_TITLE: str = Field(default="DEMO API")
    API_KEY_HEADER_NAME: str = Field(default="X-API-Key")
    CORS_ALLOW_ORIGINS: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
    )
    HF_MODEL_NAME: str = Field(
        default="google/vit-base-patch16-224",
        description="HuggingFace image-classification model.",
    )
    HF_TOP_K: int = Field(
        default=5, ge=1, le=20, description="Top-K results to return."
    )
    MAX_IMAGE_SIZE_BYTES: int = Field(
        default=10 * 1024 * 1024,
        description="Max upload size in bytes (default 10 MB).",
    )


@lru_cache
def get_settings() -> Settings:
    """Returns app settings instance."""
    return Settings()
