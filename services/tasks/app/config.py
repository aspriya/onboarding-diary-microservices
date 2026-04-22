from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@task-db:5432/task_db"
    JWT_SECRET: str = "dev-secret-key"
    SERVICE_NAME: str = "task-service"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
