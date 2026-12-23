"""Tests for the separate Job Tracker domain: Companies, Applications, Status History, Interviews, Prep Resources & Analytics."""

from datetime import datetime, timedelta, timezone

import httpx
import pytest


async def _register(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "Job Seeker Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_job_tracker_end_to_end_pipeline(client: httpx.AsyncClient):
    token = await _register(client, "jobtracker@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Empty initial dashboard
    dash0 = (await client.get("/api/job-tracker/dashboard", headers=headers)).json()
    assert dash0["total_applications"] == 0
    assert dash0["applications_in_progress"] == 0

    # 2. Create two applications across distinct companies & statuses
    app1_res = await client.post(
        "/api/job-tracker/applications",
        json={
            "company_name": "Stripe",
            "job_title": "Backend Engineer, Core Payments",
            "job_description": "Distributed payments ledger and idempotent APIs.",
            "job_posting_url": "https://stripe.com/jobs/backend",
            "company_careers_url": "https://stripe.com/jobs",
            "location": "Bengaluru",
            "work_mode": "Hybrid",
            "salary_package": "45 LPA",
            "status": "Applied",
            "personal_notes": "Focus on idempotency keys and distributed transactions.",
        },
        headers=headers,
    )
    assert app1_res.status_code == 201
    app1 = app1_res.json()
    assert app1["company_name"] == "Stripe"
    assert len(app1["status_history"]) == 1
    assert app1["status_history"][0]["to_status"] == "Applied"

    app2_res = await client.post(
        "/api/job-tracker/applications",
        json={
            "company_name": "Atlassian",
            "job_title": "Software Engineer II (Java / Backend)",
            "location": "Bengaluru",
            "work_mode": "Remote",
            "status": "Rejected",
        },
        headers=headers,
    )
    assert app2_res.status_code == 201

    # 3. Update status and verify status history transition tracking
    upd_status = await client.patch(
        f"/api/job-tracker/applications/{app1['id']}/status",
        json={"status": "Technical Interview", "note": "Cleared OA with 100% score"},
        headers=headers,
    )
    assert upd_status.status_code == 200
    assert upd_status.json()["status"] == "Technical Interview"
    assert len(upd_status.json()["status_history"]) == 2
    assert upd_status.json()["status_history"][0]["from_status"] == "Applied"
    assert upd_status.json()["status_history"][0]["to_status"] == "Technical Interview"

    # 4. Schedule upcoming interview with reminder -> creates reminder notification
    future_iso = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    iv_res = await client.post(
        "/api/job-tracker/interviews",
        json={
            "application_id": app1["id"],
            "interview_round": "System Design & Coding",
            "scheduled_at": future_iso,
            "duration_minutes": 60,
            "meeting_link": "https://zoom.us/j/123456",
            "preparation_notes": "Revise Rate Limiter and Payment Ledger HLD.",
            "reminder_enabled": True,
            "reminder_minutes_before": 60,
        },
        headers=headers,
    )
    assert iv_res.status_code == 201
    iv = iv_res.json()
    assert iv["company_name"] == "Stripe"
    assert iv["outcome"] == "Scheduled"

    # Record interview feedback without changing outcome or update outcome
    iv_upd = await client.patch(
        f"/api/job-tracker/interviews/{iv['id']}",
        json={"feedback": "Strong discussion on idempotency and shard keys."},
        headers=headers,
    )
    assert iv_upd.status_code == 200
    assert "idempotency" in iv_upd.json()["feedback"]

    # 5. Link company-specific prep resources
    pr_res = await client.post(
        "/api/job-tracker/resources",
        json={
            "company_id": app1["company_id"],
            "application_id": app1["id"],
            "category": "LeetCode Problem",
            "title": "Design Hit Counter & Rate Limiter",
            "url": "https://leetcode.com/problems/design-hit-counter/",
            "notes": "Common Stripe screening question",
        },
        headers=headers,
    )
    assert pr_res.status_code == 201
    pr = pr_res.json()
    assert pr["company_name"] == "Stripe"

    # Mark prep resource complete
    pr_upd = await client.patch(
        f"/api/job-tracker/resources/{pr['id']}",
        json={"is_completed": True},
        headers=headers,
    )
    assert pr_upd.status_code == 200
    assert pr_upd.json()["is_completed"] is True

    # 6. Verify Companies list, Dashboard, and Analytics reflect real DB state
    companies = (await client.get("/api/job-tracker/companies", headers=headers)).json()
    assert len(companies) == 2

    dash1 = (await client.get("/api/job-tracker/dashboard", headers=headers)).json()
    assert dash1["total_applications"] == 2
    assert dash1["applications_in_progress"] == 1
    assert dash1["interviews_scheduled"] == 1
    assert dash1["rejected_applications"] == 1

    analytics = (await client.get("/api/job-tracker/analytics", headers=headers)).json()
    assert analytics["total_applications"] == 2
    assert analytics["interview_conversion_rate"] == 50.0
    assert len(analytics["company_distribution"]) == 2
    assert len(analytics["upcoming_interviews"]) == 1

    # 7. Delete second application cleanly
    del_res = await client.delete(
        f"/api/job-tracker/applications/{app2_res.json()['id']}",
        headers=headers,
    )
    assert del_res.status_code == 204
    dash2 = (await client.get("/api/job-tracker/dashboard", headers=headers)).json()
    assert dash2["total_applications"] == 1
