"""Gateway configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    jwt_secret: str = "your-secret-key-change-in-production"
    service_name: str = "gateway"

    auth_service_url: str = "http://auth-service:8001"
    task_service_url: str = "http://task-service:8002"
    issue_service_url: str = "http://issue-service:8003"
    feedback_service_url: str = "http://feedback-service:8004"
    note_service_url: str = "http://note-service:8005"
    checklist_service_url: str = "http://checklist-service:8006"
    analytics_service_url: str = "http://analytics-service:8007"
    admin_service_url: str = "http://admin-service:8008"

    model_config = {"env_prefix": "", "case_sensitive": False}


settings = Settings()

ROUTES: dict[str, str] = {
    "/api/auth": settings.auth_service_url,
    "/api/tasks": settings.task_service_url,
    "/api/issues": settings.issue_service_url,
    "/api/feedback": settings.feedback_service_url,
    "/api/notes": settings.note_service_url,
    "/api/checklists": settings.checklist_service_url,
    "/api/dashboard": settings.analytics_service_url,
    "/api/analytics": settings.analytics_service_url,
    "/api/reports": settings.analytics_service_url,
    "/api/search": settings.analytics_service_url,
    "/api/manager": settings.analytics_service_url,
    "/api/admin": settings.admin_service_url,
}
