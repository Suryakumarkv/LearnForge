"""Phase 5 tests: GitHub OAuth flow, manual activity tracking, heatmap, and DSA isolation."""

import hashlib
import hmac
import json

import httpx
import pytest


async def _register(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "GitHub Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_github_connect_url_and_manual_activity(client: httpx.AsyncClient):
    token = await _register(client, "gh1@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    url_res = await client.get("/api/github/connect/url", headers=headers)
    assert url_res.status_code == 200
    assert url_res.json()["oauth_configured"] is False
    assert "GITHUB_CLIENT_ID" in url_res.json()["setup_instructions"]

    # Record manual push/commit activity
    rec_res = await client.post(
        "/api/github/activity/record",
        json={
            "repo_full_name": "surya/learnforge-dsa",
            "commit_message": "Implement Two Sum in Java",
        },
        headers=headers,
    )
    assert rec_res.status_code == 201
    commit = rec_res.json()
    assert commit["repo_full_name"] == "surya/learnforge-dsa"

    # Activity reflects commit & heatmap without leaking tokens
    act_res = await client.get("/api/github/activity", headers=headers)
    assert act_res.status_code == 200
    act = act_res.json()
    assert act["total_commits"] == 1
    assert act["commits_today"] == 1
    assert act["pushed_today"] is True
    assert "access_token" not in json.dumps(act)

    # Verify GitHub push did NOT automatically solve any DSA problem
    dsa_stats = (await client.get("/api/dsa/stats", headers=headers)).json()
    assert dsa_stats["solved_problems"] == 0


@pytest.mark.asyncio
async def test_github_webhook_hmac_verification(client: httpx.AsyncClient, monkeypatch):
    from app.core import config

    monkeypatch.setattr(config.get_settings(), "github_webhook_secret", "super-secret")
    body = json.dumps({"sender": {"login": "nonexistent"}, "commits": []}).encode("utf-8")

    bad_res = await client.post(
        "/api/github/webhook",
        content=body,
        headers={"X-Hub-Signature-256": "sha256=invalid"},
    )
    assert bad_res.status_code == 401

    sig = "sha256=" + hmac.new(b"super-secret", body, hashlib.sha256).hexdigest()
    ok_res = await client.post(
        "/api/github/webhook",
        content=body,
        headers={"X-Hub-Signature-256": sig},
    )
    assert ok_res.status_code == 200
    monkeypatch.setattr(config.get_settings(), "github_webhook_secret", "")


@pytest.mark.asyncio
async def test_github_activity_respects_user_timezone_rollover(
    client: httpx.AsyncClient, monkeypatch
):
    from datetime import date, datetime, timezone
    from app.services import github_service as gs_mod
    from app.services import time_utils as tu_mod

    # 19:15 UTC on Dec 26 is 00:45 IST on Dec 27 (Asia/Kolkata).
    fixed_utc = datetime(2026, 12, 26, 19, 15, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(gs_mod, "utcnow", lambda: fixed_utc)
    monkeypatch.setattr(gs_mod, "get_user_local_date", lambda db, uid: date(2026, 12, 27))
    assert tu_mod.utc_to_user_local_date(fixed_utc, "Asia/Kolkata") == date(2026, 12, 27)

    token = await _register(client, "gh_tz@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    rec_res = await client.post(
        "/api/github/activity/record",
        json={
            "repo_full_name": "surya/learnforge-tz",
            "commit_message": "Midnight IST commit test",
        },
        headers=headers,
    )
    assert rec_res.status_code == 201

    act_res = await client.get("/api/github/activity", headers=headers)
    assert act_res.status_code == 200
    act = act_res.json()
    assert act["commits_today"] == 1
    assert act["pushed_today"] is True
