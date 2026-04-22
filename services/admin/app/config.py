"""Admin service configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@auth-db:5432/auth_db"
    auth_service_url: str = "http://auth-service:8001"
    jwt_secret: str = "your-secret-key-change-in-production"
    service_name: str = "admin-service"

    model_config = {"env_prefix": "", "case_sensitive": False}


settings = Settings()
