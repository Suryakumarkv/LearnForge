"""Phase 6 tests: Projects Kanban, Dashboard/Analytics DB accuracy, and Settings."""

import httpx
import pytest


async def _register(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "Full Stack Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_projects_and_real_dashboard_analytics(client: httpx.AsyncClient):
    token = await _register(client, "analytics@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # Fresh user starts with 0 fake progress
    dash0 = (await client.get("/api/dashboard", headers=headers)).json()
    assert dash0["overall_progress"] == 0.0
    assert dash0["problems_solved"] == 0
    assert dash0["total_study_hours"] == 0.0
    assert dash0["projects_completed"] == 0
    assert dash0["total_projects"] >= 16

    # List seeded cross-domain projects (7 AI + 9 other domains) and complete first project + its tasks
    projects = (await client.get("/api/projects", headers=headers)).json()
    assert len(projects) >= 16
    assert projects[0]["title"] == "FastAPI Backend Application"
    ai_projects = (await client.get("/api/projects?domain=ai-engineering", headers=headers)).json()
    assert len(ai_projects) == 7

    first_proj = projects[0]
    for task in first_proj["tasks"]:
        await client.patch(
            f"/api/projects/tasks/{task['id']}",
            json={"status": "Completed"},
            headers=headers,
        )
    upd_proj = (
        await client.patch(
            f"/api/projects/{first_proj['id']}",
            json={
                "status": "Completed",
                "github_repo_url": "https://github.com/surya/fastapi-backend",
            },
            headers=headers,
        )
    ).json()
    assert upd_proj["progress_percentage"] == 100.0

    # Complete a study session & solve a DSA problem
    sess = (
        await client.post(
            "/api/study-sessions/start",
            json={"category": "dsa", "title": "Two Sum"},
            headers=headers,
        )
    ).json()
    await client.post(
        f"/api/study-sessions/{sess['id']}/stop",
        json={"duration_minutes_override": 60},
        headers=headers,
    )

    problems = (await client.get("/api/dsa/problems", headers=headers)).json()
    await client.post(
        f"/api/dsa/problems/{problems[0]['id']}/solve",
        json={"language": "Java", "outcome": "Solved"},
        headers=headers,
    )

    # Verify dashboard & analytics reflect real DB actions
    dash1 = (await client.get("/api/dashboard", headers=headers)).json()
    assert dash1["projects_completed"] == 1
    assert dash1["problems_solved"] == 1
    assert dash1["total_study_hours"] == 1.0
    assert dash1["current_streak_days"] >= 1
    assert dash1["overall_progress"] > 0.0

    analytics = (await client.get("/api/analytics?days=30", headers=headers)).json()
    assert analytics["range_days"] == 30
    assert analytics["weekly_learning_hours"] == 1.0
    assert analytics["projects_completed"] == 1
    assert len(analytics["roadmap_completion"]) == 7


@pytest.mark.asyncio
async def test_settings_and_onboarding_persistence(client: httpx.AsyncClient):
    token = await _register(client, "settings@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    upd = await client.patch(
        "/api/settings",
        json={
            "daily_study_minutes": 210,
            "ai_allocation_minutes": 120,
            "dsa_allocation_minutes": 60,
            "project_revision_minutes": 30,
            "timezone": "Asia/Kolkata",
            "theme_mode": "light",
            "onboarding_completed": True,
        },
        headers=headers,
    )
    assert upd.status_code == 200
    body = upd.json()
    assert body["onboarding_completed"] is True
    assert body["preferences"]["daily_study_minutes"] == 210
    assert body["preferences"]["theme_mode"] == "light"
