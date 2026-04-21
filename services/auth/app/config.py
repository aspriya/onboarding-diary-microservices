"""Auth service configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@auth-db:5432/auth_db"
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_expires_days: int = 7
    service_name: str = "auth-service"

    model_config = {"env_prefix": "", "case_sensitive": False}


settings = Settings()
