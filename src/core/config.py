import logging
from typing import Any, Final, Literal, Self

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevelName = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

_LOG_LEVEL_MAP: Final[dict[LogLevelName, int]] = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


class Settings(BaseSettings):
    app_name: str = "Paya University Fault Management API"
    environment: Literal["dev", "prod"] = "dev"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    # 60 minutes * 24 hours * 7 days = 7 days
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    # CORS: JSON list in .env, e.g. CORS_ALLOWED_ORIGINS=["http://localhost:3000"]
    CORS_ALLOWED_ORIGINS: list[str] = ["*"]

    # Database
    database_type: Literal["sqlite", "postgresql"] = "sqlite"
    database_location: str | None = "data/paya.db"
    # PostgreSQL specific
    database_db: str | None = None
    database_server: str | None = None
    database_user: str | None = None
    database_password: str | None = None

    # Logging
    log_level: LogLevelName | None = None

    model_config = SettingsConfigDict(
        extra="ignore",
        case_sensitive=False,
        env_file=".env",
    )

    @field_validator("log_level", mode="before")
    @classmethod
    def normalize_log_level(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip().upper()
        return value

    def model_post_init(self, context: Any, /) -> None:
        if self.log_level is None:
            self.log_level = "WARNING" if self.environment == "prod" else "INFO"

    @property
    def log_level_int(self) -> int:
        """Numeric stdlib logging level corresponding to ``log_level``."""
        return _LOG_LEVEL_MAP[self.log_level or "INFO"]

    @model_validator(mode="after")
    def validate_settings(self) -> Self:
        if self.environment == "prod":
            if "*" in self.CORS_ALLOWED_ORIGINS:
                raise ValueError(
                    "CORS_ALLOWED_ORIGINS must list explicit origins when ENVIRONMENT=prod"
                )
            if self.SECRET_KEY == "dev-secret-key-change-in-production":
                raise ValueError("SECRET_KEY must be changed when ENVIRONMENT=prod")

        if self.database_type == "sqlite":
            if not self.database_location:
                raise ValueError(
                    "database_location must be set when database_type=sqlite"
                )
        elif not all(
            [
                self.database_db,
                self.database_server,
                self.database_user,
                self.database_password,
            ]
        ):
            raise ValueError(
                "database_db, database_server, database_user, and database_password "
                "must be set when database_type=postgresql"
            )

        return self


settings = Settings()
