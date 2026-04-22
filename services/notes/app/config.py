from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://localhost:5432/notes_db"
    JWT_SECRET: str
    SERVICE_NAME: str = "note-service"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
