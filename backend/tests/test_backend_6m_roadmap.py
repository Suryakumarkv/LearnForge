"""Tests for the 6-Month Backend Engineering Roadmap, 30-Milestone Tracker, and Daily Deliverables."""

import httpx
import pytest


async def _register(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "Backend 6M Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_backend_6m_roadmap_milestones_and_skills(client: httpx.AsyncClient):
    token = await _register(client, "backend6m@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    res = await client.get("/api/backend-roadmap", headers=headers)
    assert res.status_code == 200
    data = res.json()

    assert data["milestones_total"] == 30
    assert data["milestones_completed"] == 0
    assert len(data["milestone_months"]) == 6
    assert all(len(m["milestones"]) == 5 for m in data["milestone_months"])
    assert len(data["skill_pillars"]) == 12
    assert len(data["months_sequence"]) == 6
    assert sum(len(m["weeks"]) for m in data["months_sequence"]) == 24
    assert len(data["flagship_projects"]) == 4
    assert len(data["curated_resources"]) == 14
    assert len(data["target_standards"]) == 13
    assert data["today_deliverables"]["total_count"] == 4
    assert data["today_deliverables"]["total_estimated_minutes"] == 180

    # Toggle first milestone and verify persistence
    first_ms = data["milestone_months"][0]["milestones"][0]
    ms_upd = await client.patch(
        f"/api/backend-roadmap/milestones/{first_ms['id']}",
        json={"is_completed": True},
        headers=headers,
    )
    assert ms_upd.status_code == 200
    assert ms_upd.json()["is_completed"] is True

    # Toggle a skill item and verify persistence
    first_skill = data["skill_pillars"][0]["items"][0]
    sk_upd = await client.patch(
        f"/api/backend-roadmap/skills/{first_skill['id']}",
        json={"is_completed": True, "notes": "Completed core syntax & data types"},
        headers=headers,
    )
    assert sk_upd.status_code == 200
    assert sk_upd.json()["is_completed"] is True

    data_after = (await client.get("/api/backend-roadmap", headers=headers)).json()
    assert data_after["milestones_completed"] == 1
    assert data_after["skills_completed"] == 1

    # Reset 30-milestone tracker
    reset_res = await client.post("/api/backend-roadmap/milestones/reset", headers=headers)
    assert reset_res.status_code == 200
    assert reset_res.json()["milestones_completed"] == 0

    # Verify flagship projects are also accessible via Projects API without affecting AI Engineering count
    backend_projs = (
        await client.get("/api/projects?domain=python-fastapi-backend", headers=headers)
    ).json()
    assert len(backend_projs) == 4
    ai_projs = (
        await client.get("/api/projects?domain=ai-engineering", headers=headers)
    ).json()
    assert len(ai_projs) == 7


@pytest.mark.asyncio
async def test_daily_deliverables_lifecycle_and_week_sync(client: httpx.AsyncClient):
    token = await _register(client, "deliverables@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    day0 = (await client.get("/api/backend-roadmap/deliverables", headers=headers)).json()
    assert day0["current_week"] == 1
    assert day0["current_month"] == 1
    assert day0["completed_count"] == 0
    assert len(day0["items"]) == 4

    # Switch to Week 12 (Month 3) and regenerate uncompleted auto deliverables
    cfg_res = await client.patch(
        "/api/backend-roadmap/config",
        json={"current_week": 12},
        headers=headers,
    )
    assert cfg_res.status_code == 200
    assert cfg_res.json()["current_week"] == 12

    regen = (
        await client.post("/api/backend-roadmap/deliverables/regenerate", headers=headers)
    ).json()
    assert regen["current_week"] == 12
    assert regen["current_month"] == 3
    assert "Idempotent" in regen["items"][0]["title"] or "RabbitMQ" in regen["week_title"]

    # Mark first auto deliverable complete with proof & GitHub URL
    target_id = regen["items"][0]["id"]
    patch_res = await client.patch(
        f"/api/backend-roadmap/deliverables/{target_id}",
        json={
            "is_completed": True,
            "actual_minutes": 95,
            "proof_note": "Implemented idempotency-key deduplication + DLQ handler",
            "github_url": "https://github.com/surya/ecommerce-backend/commit/abc123",
        },
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["is_completed"] is True
    assert patch_res.json()["actual_minutes"] == 95

    # Create a custom daily deliverable and verify deletion
    add_res = await client.post(
        "/api/backend-roadmap/deliverables",
        json={
            "track": "project",
            "title": "Write pytest integration tests for checkout idempotency",
            "acceptance_criteria": "All 5 checkout edge cases green in CI",
            "estimated_minutes": 35,
        },
        headers=headers,
    )
    assert add_res.status_code == 201
    day1 = add_res.json()
    assert day1["total_count"] == 5
    custom_item = next(i for i in day1["items"] if i["is_custom"])

    del_res = await client.delete(
        f"/api/backend-roadmap/deliverables/{custom_item['id']}",
        headers=headers,
    )
    assert del_res.status_code == 204

    day_final = (await client.get("/api/backend-roadmap/deliverables", headers=headers)).json()
    assert day_final["total_count"] == 4
    assert day_final["completed_count"] == 1
