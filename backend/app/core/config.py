
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    app_name: str = "LocalSEO AI API"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    log_level: Literal[
        "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
    ] = "INFO"

    postgres_db: str = Field(validation_alias="POSTGRES_DB")
    postgres_user: str = Field(validation_alias="POSTGRES_USER")
    postgres_password: SecretStr = Field(
        validation_alias="POSTGRES_PASSWORD"
    )
    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5432

    redis_url: str = "redis://127.0.0.1:6379/0"

    jwt_secret_key: SecretStr = Field(
        validation_alias="LOCALSEO_JWT_SECRET_KEY",
        min_length=32,
    )
    jwt_algorithm: Literal["HS256"] = Field(
        default="HS256",
        validation_alias="LOCALSEO_JWT_ALGORITHM",
    )
    access_token_expire_minutes: int = Field(
        default=30,
        ge=1,
        le=1440,
        validation_alias="LOCALSEO_ACCESS_TOKEN_EXPIRE_MINUTES",
    )


    refresh_token_expire_days: int = Field(
        default=7,
        ge=1,
        le=90,
        validation_alias="LOCALSEO_REFRESH_TOKEN_EXPIRE_DAYS",
    )


    refresh_cookie_name: str = Field(
        default="localseo_refresh",
        validation_alias="LOCALSEO_REFRESH_COOKIE_NAME",
    )
    refresh_cookie_secure: bool = Field(
        default=False,
        validation_alias="LOCALSEO_REFRESH_COOKIE_SECURE",
    )
    refresh_cookie_samesite: Literal["lax", "strict", "none"] = Field(
        default="lax",
        validation_alias="LOCALSEO_REFRESH_COOKIE_SAMESITE",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="LOCALSEO_",
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


settings = Settings()
