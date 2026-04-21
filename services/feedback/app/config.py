"""Application configuration via environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Feedback service settings."""

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/feedback_db"
    SERVICE_NAME: str = "feedback-service"
    DEBUG: bool = False

    model_config = {"env_prefix": "", "case_sensitive": True}


settings = Settings()
