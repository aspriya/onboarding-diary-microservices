import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
def recruit_headers() -> dict[str, str]:
    return {
        "X-User-Id": "user-001",
        "X-User-Email": "recruit@example.com",
        "X-User-Role": "recruit",
    }


@pytest.fixture
def manager_headers() -> dict[str, str]:
    return {
        "X-User-Id": "manager-001",
        "X-User-Email": "manager@example.com",
        "X-User-Role": "manager",
    }


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {
        "X-User-Id": "admin-001",
        "X-User-Email": "admin@example.com",
        "X-User-Role": "admin",
    }


@pytest.fixture
def sample_tasks() -> list[dict]:
    return [
        {
            "id": "t1",
            "title": "Setup dev environment",
            "description": "Install all tools",
            "status": "Completed",
            "category": "Setup",
            "created_at": "2026-04-10T10:00:00Z",
            "updated_at": "2026-04-15T10:00:00Z",
        },
        {
            "id": "t2",
            "title": "Read onboarding docs",
            "description": "Go through wiki",
            "status": "InProgress",
            "category": "Learning",
            "created_at": "2026-04-12T10:00:00Z",
            "updated_at": "2026-04-16T10:00:00Z",
        },
        {
            "id": "t3",
            "title": "First PR",
            "description": "Submit first pull request",
            "status": "Blocked",
            "category": "Development",
            "created_at": "2026-04-14T10:00:00Z",
            "updated_at": "2026-04-17T10:00:00Z",
        },
    ]


@pytest.fixture
def sample_issues() -> list[dict]:
    return [
        {
            "id": "i1",
            "title": "VPN not working",
            "description": "Cannot connect to VPN",
            "severity": "High",
            "status": "Open",
            "created_at": "2026-04-11T10:00:00Z",
            "updated_at": "2026-04-14T10:00:00Z",
        },
        {
            "id": "i2",
            "title": "Slack access",
            "description": "Need Slack channel access",
            "severity": "Low",
            "status": "Resolved",
            "created_at": "2026-04-10T10:00:00Z",
            "updated_at": "2026-04-12T10:00:00Z",
        },
    ]


@pytest.fixture
def sample_feedback() -> list[dict]:
    return [
        {
            "id": "f1",
            "title": "Great onboarding",
            "description": "Very smooth process",
            "type": "Positive",
            "created_at": "2026-04-13T10:00:00Z",
            "updated_at": "2026-04-13T10:00:00Z",
        },
    ]


@pytest.fixture
def sample_notes() -> list[dict]:
    return [
        {
            "id": "n1",
            "title": "Meeting notes",
            "description": "First team standup",
            "category": "Meetings",
            "created_at": "2026-04-11T10:00:00Z",
            "updated_at": "2026-04-11T10:00:00Z",
        },
        {
            "id": "n2",
            "title": "Architecture overview",
            "description": "System design notes",
            "category": "Technical",
            "created_at": "2026-04-12T10:00:00Z",
            "updated_at": "2026-04-15T10:00:00Z",
        },
    ]


@pytest.fixture
def async_client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")
