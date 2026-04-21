from unittest.mock import AsyncMock, patch

import pytest


@pytest.mark.asyncio
async def test_dashboard_summary(async_client, recruit_headers):
    mock_stats = {
        "tasks": {"total": 10, "completed": 5, "in_progress": 3, "blocked": 2},
        "issues": {"total": 5, "open": 2, "resolved": 3},
        "feedback": {"total": 3},
        "notes": {"total": 7},
    }
    with patch("app.routes.dashboard.get_all_stats", new_callable=AsyncMock, return_value=mock_stats):
        resp = await async_client.get("/api/dashboard/summary", headers=recruit_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["tasks"]["total"] == 10
    assert data["tasks"]["completed"] == 5
    assert data["issues"]["total"] == 5
    assert data["feedback"]["total"] == 3
    assert data["notes"]["total"] == 7


@pytest.mark.asyncio
async def test_dashboard_activity(async_client, recruit_headers, sample_tasks, sample_issues, sample_feedback, sample_notes):
    with (
        patch("app.routes.dashboard.get_tasks_list", new_callable=AsyncMock, return_value=sample_tasks),
        patch("app.routes.dashboard.get_issues_list", new_callable=AsyncMock, return_value=sample_issues),
        patch("app.routes.dashboard.get_feedback_list", new_callable=AsyncMock, return_value=sample_feedback),
        patch("app.routes.dashboard.get_notes_list", new_callable=AsyncMock, return_value=sample_notes),
    ):
        resp = await async_client.get("/api/dashboard/activity", headers=recruit_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) <= 10
    assert len(data) == len(sample_tasks) + len(sample_issues) + len(sample_feedback) + len(sample_notes)
    # Should be sorted by updated_at descending
    dates = [item["updated_at"] for item in data]
    assert dates == sorted(dates, reverse=True)


@pytest.mark.asyncio
async def test_task_status_chart(async_client, recruit_headers, sample_tasks):
    with patch("app.routes.analytics.get_tasks_list", new_callable=AsyncMock, return_value=sample_tasks):
        resp = await async_client.get("/api/analytics/tasks/status", headers=recruit_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    status_map = {d["status"]: d["count"] for d in data}
    assert status_map["Completed"] == 1
    assert status_map["InProgress"] == 1
    assert status_map["Blocked"] == 1


@pytest.mark.asyncio
async def test_search_with_query(async_client, recruit_headers, sample_tasks, sample_issues, sample_feedback, sample_notes):
    with (
        patch("app.routes.search.get_tasks_list", new_callable=AsyncMock, return_value=sample_tasks),
        patch("app.routes.search.get_issues_list", new_callable=AsyncMock, return_value=sample_issues),
        patch("app.routes.search.get_feedback_list", new_callable=AsyncMock, return_value=sample_feedback),
        patch("app.routes.search.get_notes_list", new_callable=AsyncMock, return_value=sample_notes),
    ):
        resp = await async_client.get("/api/search?q=onboarding", headers=recruit_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] >= 1
    # "onboarding" should match "Read onboarding docs" and "Great onboarding"
    titles = [item["title"] for item in body["data"]]
    assert any("onboarding" in t.lower() for t in titles)


@pytest.mark.asyncio
async def test_search_empty_query(async_client, recruit_headers):
    resp = await async_client.get("/api/search?q=", headers=recruit_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 0
    assert body["data"] == []


@pytest.mark.asyncio
async def test_export_tasks_csv(async_client, recruit_headers, sample_tasks):
    with patch("app.routes.reports.get_tasks_list", new_callable=AsyncMock, return_value=sample_tasks):
        resp = await async_client.get("/api/reports/tasks/csv", headers=recruit_headers)
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    lines = resp.text.strip().split("\n")
    assert len(lines) == len(sample_tasks) + 1  # header + data rows
    assert "title" in lines[0]


@pytest.mark.asyncio
async def test_full_report(async_client, recruit_headers, sample_tasks, sample_issues, sample_feedback, sample_notes):
    user_info = {"name": "Test User", "email": "recruit@example.com", "department": "Engineering"}
    with (
        patch("app.routes.reports.get_user_by_id", new_callable=AsyncMock, return_value=user_info),
        patch("app.routes.reports.get_tasks_list", new_callable=AsyncMock, return_value=sample_tasks),
        patch("app.routes.reports.get_issues_list", new_callable=AsyncMock, return_value=sample_issues),
        patch("app.routes.reports.get_feedback_list", new_callable=AsyncMock, return_value=sample_feedback),
        patch("app.routes.reports.get_notes_list", new_callable=AsyncMock, return_value=sample_notes),
    ):
        resp = await async_client.get("/api/reports/full", headers=recruit_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["user"]["name"] == "Test User"
    assert data["tasks"]["total"] == 3
    assert data["issues"]["total"] == 2
    assert data["feedback"]["total"] == 1
    assert data["notes"]["total"] == 2
    assert "generated_at" in data


@pytest.mark.asyncio
async def test_manager_recruits_list(async_client, manager_headers):
    recruits = [
        {"id": "user-001", "name": "Recruit One", "email": "r1@example.com", "role": "recruit"},
        {"id": "user-002", "name": "Recruit Two", "email": "r2@example.com", "role": "recruit"},
    ]
    with patch("app.routes.manager.get_users", new_callable=AsyncMock, return_value=recruits):
        resp = await async_client.get("/api/manager/recruits", headers=manager_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 2


@pytest.mark.asyncio
async def test_recruit_cannot_view_others(async_client, recruit_headers):
    """Recruits should get 403 when accessing manager endpoints."""
    resp = await async_client.get("/api/manager/recruits", headers=recruit_headers)
    assert resp.status_code == 403
