from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://localhost:5432/checklists"
    JWT_SECRET: str
    AUTH_SERVICE_URL: str = "http://auth-service:8001"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
