# Base configuration for the application
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Name of the application:
    app_name: str = Field(default="Flower Seed Price App", alias="APP_NAME")

    # debug mode for development, should be False in production
    debug: bool = Field(default=True, alias="DEBUG")

    # Database connection URL, example: "postgresql+asyncpg://user:password@localhost/dbname"
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5433/flower_seed_app",
        alias="DATABASE_URL",
    )

    # Redis connection URL, example: "redis://localhost:6379/0"
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    # log level for application logs
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Read values from the .env file; extra="ignore" means unknown variables will not break the app
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
