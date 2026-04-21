from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    SERVICE_NAME: str = "issue-service"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
