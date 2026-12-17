"""Phase 1 tests: health check and JWT authentication lifecycle."""

import httpx
import pytest


@pytest.mark.asyncio
async def test_health_check(client: httpx.AsyncClient):
    res = await client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["app"] == "LearnForge"


@pytest.mark.asyncio
async def test_register_login_and_me(client: httpx.AsyncClient):
    register_res = await client.post(
        "/api/auth/register",
        json={
            "email": "learner@learnforge.dev",
            "full_name": "Surya Kumar",
            "password": "StrongPassword123!",
        },
    )
    assert register_res.status_code == 201
    reg_body = register_res.json()
    assert reg_body["access_token"]
    assert reg_body["user"]["email"] == "learner@learnforge.dev"
    assert reg_body["user"]["preferences"]["timezone"] == "Asia/Kolkata"
    assert reg_body["user"]["preferences"]["dsa_language"] == "Java"

    # Duplicate email rejected
    dup_res = await client.post(
        "/api/auth/register",
        json={
            "email": "learner@learnforge.dev",
            "full_name": "Duplicate",
            "password": "StrongPassword123!",
        },
    )
    assert dup_res.status_code == 409

    # Login succeeds
    login_res = await client.post(
        "/api/auth/login",
        json={
            "email": "learner@learnforge.dev",
            "password": "StrongPassword123!",
        },
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    # Protected /me endpoint works
    me_res = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["full_name"] == "Surya Kumar"

    # Unauthenticated /me rejected
    unauth_res = await client.get("/api/auth/me")
    assert unauth_res.status_code == 401
