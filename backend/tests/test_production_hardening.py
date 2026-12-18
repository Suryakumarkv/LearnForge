"""Production hardening tests: /health, /ready, JWT refresh, token encryption, webhook dedupe, cron."""

import hashlib
import hmac
import json

import httpx
import pytest


@pytest.mark.asyncio
async def test_health_and_readiness_endpoints(client: httpx.AsyncClient):
    health = await client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    ready = await client.get("/ready")
    assert ready.status_code == 200
    body = ready.json()
    assert body["status"] == "ready"
    assert body["database"]["status"] == "ok"
    assert "sqlite" not in json.dumps(body).lower()
    assert "password" not in json.dumps(body).lower()


@pytest.mark.asyncio
async def test_security_headers_and_refresh_token_flow(client: httpx.AsyncClient):
    reg = await client.post(
        "/api/auth/register",
        json={
            "email": "prodtest@learnforge.dev",
            "full_name": "Prod Tester",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    assert reg.headers.get("x-content-type-options") == "nosniff"
    assert reg.headers.get("x-frame-options") == "DENY"
    tokens = reg.json()
    assert tokens["refresh_token"]

    # Refresh token must NOT authenticate regular API endpoints directly
    bad_me = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
    )
    assert bad_me.status_code == 401

    # Exchanging refresh token yields a fresh access + refresh pair
    refreshed = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    new_tokens = refreshed.json()
    ok_me = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {new_tokens['access_token']}"},
    )
    assert ok_me.status_code == 200


def test_secret_encryption_and_log_redaction():
    from app.core.logging import redact_sensitive
    from app.core.security import decrypt_secret, encrypt_secret

    raw = "gho_superSecretToken12345"
    enc = encrypt_secret(raw)
    assert enc.startswith("enc:v1:")
    assert raw not in enc
    assert decrypt_secret(enc) == raw
    assert decrypt_secret("legacy-plain-token") == "legacy-plain-token"

    scrubbed = redact_sensitive(
        "Failed calling postgresql+psycopg://user:SuperSecretPass@ep-123.neon.tech/db with Bearer abc.def.ghi and ghp_12345"
    )
    assert "SuperSecretPass" not in scrubbed
    assert "abc.def.ghi" not in scrubbed
    assert "ghp_12345" not in scrubbed


@pytest.mark.asyncio
async def test_webhook_deduplication_and_cron_tick(
    client: httpx.AsyncClient, db_session, monkeypatch
):
    from app.core import config
    from app.models.github import GitHubAccount

    reg = await client.post(
        "/api/auth/register",
        json={
            "email": "hookuser@learnforge.dev",
            "full_name": "Hook User",
            "password": "StrongPassword123!",
        },
    )
    user_id = reg.json()["user"]["id"]
    import uuid

    db_session.add(
        GitHubAccount(
            user_id=uuid.UUID(user_id),
            github_user_id="99999",
            username="octo-learner",
        )
    )
    db_session.commit()

    monkeypatch.setattr(config.get_settings(), "github_webhook_secret", "hook-secret")
    payload = {
        "sender": {"login": "octo-learner"},
        "repository": {"full_name": "octo-learner/learnforge-dsa"},
        "after": "sha999",
        "commits": [{"id": "c1", "message": "Add Binary Search", "url": "https://github.com/c1"}],
    }
    raw = json.dumps(payload).encode("utf-8")
    sig = "sha256=" + hmac.new(b"hook-secret", raw, hashlib.sha256).hexdigest()

    first = await client.post(
        "/api/github/webhook",
        content=raw,
        headers={"X-Hub-Signature-256": sig, "X-GitHub-Delivery": "delivery-abc-1"},
    )
    assert first.status_code == 200
    assert first.json()["status"] == "recorded"

    dup = await client.post(
        "/api/github/webhook",
        content=raw,
        headers={"X-Hub-Signature-256": sig, "X-GitHub-Delivery": "delivery-abc-1"},
    )
    assert dup.status_code == 200
    assert dup.json()["status"] == "duplicate"
    monkeypatch.setattr(config.get_settings(), "github_webhook_secret", "")

    # Cron endpoint requires valid CRON_SECRET
    monkeypatch.setattr(config.get_settings(), "cron_secret", "cron-secret-123")
    unauth = await client.post("/api/internal/cron/tick")
    assert unauth.status_code == 401
    ok_cron = await client.post(
        "/api/internal/cron/tick",
        headers={"X-Cron-Secret": "cron-secret-123"},
    )
    assert ok_cron.status_code == 200
    assert ok_cron.json()["status"] == "ok"
    monkeypatch.setattr(config.get_settings(), "cron_secret", "")


@pytest.mark.asyncio
async def test_rate_limiter_returns_429_when_exceeded(client: httpx.AsyncClient, monkeypatch):
    from app.core import config
    from app.core.redis_client import cache

    cache._counters.clear()
    settings = config.get_settings()
    monkeypatch.setattr(settings, "rate_limit_enabled", True)
    monkeypatch.setattr(settings, "rate_limit_auth_per_minute", 2)

    headers = {"X-Forwarded-For": "203.0.113.99"}
    r1 = await client.post("/api/auth/login", json={"email": "a@b.com", "password": "x"}, headers=headers)
    r2 = await client.post("/api/auth/login", json={"email": "a@b.com", "password": "x"}, headers=headers)
    r3 = await client.post("/api/auth/login", json={"email": "a@b.com", "password": "x"}, headers=headers)
    assert r1.status_code == 401
    assert r2.status_code == 401
    assert r3.status_code == 429
    assert r3.headers.get("retry-after") == "60"


def test_user_local_date_respects_timezone(db_session):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from app.core.security import hash_password
    from app.repositories.user_repository import UserRepository
    from app.services.time_utils import get_user_local_date

    repo = UserRepository(db_session)
    user = repo.create_user(
        email="tz@learnforge.dev",
        full_name="Timezone Tester",
        hashed_password=hash_password("StrongPassword123!"),
    )
    assert get_user_local_date(db_session, user.id) == datetime.now(ZoneInfo("Asia/Kolkata")).date()
    user.preferences.timezone = "Pacific/Honolulu"
    db_session.commit()
    assert get_user_local_date(db_session, user.id) == datetime.now(ZoneInfo("Pacific/Honolulu")).date()


@pytest.mark.asyncio
async def test_random_mock_and_analytics_phase_eager_load(client: httpx.AsyncClient):
    reg = await client.post(
        "/api/auth/register",
        json={
            "email": "perf@learnforge.dev",
            "full_name": "Perf Tester",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    rand_res = await client.get("/api/dsa/random", headers=headers)
    assert rand_res.status_code == 200
    assert rand_res.json()["canonical_slug"]

    mock_res = await client.get("/api/dsa/mock-interview", headers=headers)
    assert mock_res.status_code == 200
    assert len(mock_res.json()["problems"]) == 3

    analytics_res = await client.get("/api/analytics?days=30", headers=headers)
    assert analytics_res.status_code == 200
    assert len(analytics_res.json()["roadmap_completion"]) == 7
