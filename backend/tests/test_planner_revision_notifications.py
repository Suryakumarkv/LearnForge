"""Phase 4 tests: Daily planner, rollover, study timer, spaced repetition, and reminders."""

from datetime import date, timedelta

import httpx
import pytest


async def _register(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "Planner Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_daily_plan_rollover_and_study_timer(client: httpx.AsyncClient):
    token = await _register(client, "planner@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # Generate yesterday's plan and leave tasks incomplete
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    yest_res = await client.get(f"/api/daily-plans/today?target_date={yesterday}", headers=headers)
    assert yest_res.status_code == 200
    assert yest_res.json()["completion_percentage"] == 0.0

    # Get today's plan
    today_res = await client.get("/api/daily-plans/today", headers=headers)
    assert today_res.status_code == 200
    plan = today_res.json()
    assert plan["target_minutes"] == 180
    assert plan["recommended_ai"]["topic_title"] == "Python fundamentals"
    assert len(plan["recommended_dsa"]) == 2
    assert plan["completion_percentage"] == 0.0

    # Complete first task and verify live completion percentage updates
    first_task = plan["tasks"][0]
    upd = await client.patch(
        f"/api/daily-plans/tasks/{first_task['id']}",
        json={"is_completed": True, "actual_minutes": 60},
        headers=headers,
    )
    assert upd.status_code == 200
    assert upd.json()["is_completed"] is True

    today_after = (await client.get("/api/daily-plans/today", headers=headers)).json()
    assert today_after["completed_tasks_count"] == 1
    assert today_after["completion_percentage"] > 0.0

    # Rollover yesterday's incomplete tasks
    roll_res = await client.post(
        f"/api/daily-plans/rollover?from_date={yesterday}",
        headers=headers,
    )
    assert roll_res.status_code == 200

    # Study timer start & stop linked to a topic
    topic_id = plan["recommended_ai"]["topic_id"]
    start_res = await client.post(
        "/api/study-sessions/start",
        json={
            "category": "ai",
            "title": "Study Python fundamentals",
            "topic_id": topic_id,
        },
        headers=headers,
    )
    assert start_res.status_code == 200
    sess_id = start_res.json()["id"]
    assert start_res.json()["is_active"] is True

    stop_res = await client.post(
        f"/api/study-sessions/{sess_id}/stop",
        json={"notes": "Finished core syntax.", "duration_minutes_override": 45},
        headers=headers,
    )
    assert stop_res.status_code == 200
    assert stop_res.json()["is_active"] is False
    assert stop_res.json()["duration_minutes"] == 45


@pytest.mark.asyncio
async def test_spaced_repetition_and_reminders(client: httpx.AsyncClient):
    token = await _register(client, "revision@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # Solve a DSA problem -> automatically creates Day 1 RevisionSchedule
    problems = (await client.get("/api/dsa/problems", headers=headers)).json()
    prob_id = problems[0]["id"]
    await client.post(
        f"/api/dsa/problems/{prob_id}/solve",
        json={"language": "Java", "outcome": "Solved", "confidence_score": 4},
        headers=headers,
    )

    rev_center = (await client.get("/api/revisions", headers=headers)).json()
    assert len(rev_center["upcoming"]) == 1
    rev_id = rev_center["upcoming"][0]["id"]
    assert rev_center["upcoming"][0]["interval_days"] == 1

    # Review Easy -> advances to Day 3
    easy_res = await client.post(
        f"/api/revisions/{rev_id}/review",
        json={"rating": "Easy"},
        headers=headers,
    )
    assert easy_res.status_code == 200
    assert easy_res.json()["interval_days"] == 3
    assert easy_res.json()["stage_index"] == 1

    # Review Difficult -> resets to Day 1 and marks Weak
    diff_res = await client.post(
        f"/api/revisions/{rev_id}/review",
        json={"rating": "Difficult", "notes": "Forgot optimal invariant"},
        headers=headers,
    )
    assert diff_res.status_code == 200
    assert diff_res.json()["interval_days"] == 1
    assert diff_res.json()["status"] == "Weak"

    # Reminder rules & evaluation
    rules = (await client.get("/api/notifications/rules", headers=headers)).json()
    assert len(rules) == 4

    # Set first rule time to 00:00 so it is definitely due now
    await client.patch(
        f"/api/notifications/rules/{rules[0]['id']}",
        json={"reminder_time": "00:00"},
        headers=headers,
    )
    eval_res = await client.post("/api/notifications/evaluate-reminders", headers=headers)
    assert eval_res.status_code == 200
    assert len(eval_res.json()) >= 1

    # Mark all read
    read_all = await client.post("/api/notifications/read-all", headers=headers)
    assert read_all.status_code == 200
    assert read_all.json()["marked_read"] >= 1
    after_read = (await client.get("/api/notifications", headers=headers)).json()
    assert all(n["is_read"] for n in after_read)

    # Clear all notifications (and verify revision alert doesn't resurrect on re-eval same day)
    cleared = await client.delete("/api/notifications", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["cleared"] >= 1
    assert (await client.get("/api/notifications", headers=headers)).json() == []
    reeval = await client.post("/api/notifications/evaluate-reminders", headers=headers)
    assert reeval.status_code == 200
    assert reeval.json() == []


@pytest.mark.asyncio
async def test_dynamic_domain_switch_and_custom_topic(client: httpx.AsyncClient):
    token = await _register(client, "dynamic_study@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # Ensure roadmap seeded and get phase id from system-design
    sd_res = await client.get("/api/roadmaps?domain=system-design", headers=headers)
    assert sd_res.status_code == 200
    phase_id = sd_res.json()["phases"][0]["id"]

    # Add a custom topic dynamically to System Design roadmap
    add_res = await client.post(
        "/api/topics",
        json={
            "phase_id": phase_id,
            "title": "Consistent Hashing Deep Dive",
            "description": "Virtual nodes and ring partitioning",
            "difficulty": "Intermediate",
            "estimated_minutes": 45,
            "practice_task": "Implement consistent hash ring in Python",
        },
        headers=headers,
    )
    assert add_res.status_code == 201
    custom_topic_id = add_res.json()["id"]

    # Switch active study roadmap domain dynamically and refresh daily plan
    switch_res = await client.post(
        "/api/daily-plans/switch-domain?domain=system-design&dsa_language=Python", headers=headers
    )
    assert switch_res.status_code == 200
    me_res = await client.get("/api/auth/me", headers=headers)
    assert me_res.json()["preferences"]["active_domain_slug"] == "system-design"
    assert me_res.json()["preferences"]["dsa_language"] == "Python"
    assert any(
        "Python DSA Practice:" in t["title"] for t in switch_res.json()["tasks"]
    )

    # Guest user should not default to forced Java in daily tasks
    guest_res = await client.post("/api/auth/guest")
    assert guest_res.status_code == 201
    g_headers = {"Authorization": f"Bearer {guest_res.json()['access_token']}"}
    g_plan = (await client.get("/api/daily-plans/today", headers=g_headers)).json()
    assert not any(t["title"].startswith("Java DSA Practice:") for t in g_plan["tasks"])
    assert any(t["title"].startswith("Coding Practice:") for t in g_plan["tasks"])

    # Delete the custom topic cleanly
    del_res = await client.delete(f"/api/topics/{custom_topic_id}", headers=headers)
    assert del_res.status_code == 204
