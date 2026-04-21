from functools import lru_cache

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env")

    AUTH_SERVICE_URL: str = "http://auth-service:8001"
    TASK_SERVICE_URL: str = "http://task-service:8002"
    ISSUE_SERVICE_URL: str = "http://issue-service:8003"
    FEEDBACK_SERVICE_URL: str = "http://feedback-service:8004"
    NOTE_SERVICE_URL: str = "http://note-service:8005"
    JWT_SECRET: str = "dev-secret-key"


@lru_cache
def get_settings() -> Settings:
    return Settings()
