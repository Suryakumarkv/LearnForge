"""Architectural boundary & cross-cutting tests enforcing Modular Monolith separation."""

from pathlib import Path

import httpx
import pytest


BACKEND_APP_DIR = Path(__file__).resolve().parent.parent / "app"


def test_routers_do_not_execute_direct_sqlalchemy_queries():
    """Layer B (API Layer) must delegate to Services, never query ORM/SQL directly."""
    routers_dir = BACKEND_APP_DIR / "api" / "routers"
    for py_file in routers_dir.glob("*.py"):
        if py_file.name == "__init__.py":
            continue
        source = py_file.read_text(encoding="utf-8")
        assert "select(" not in source, f"Router {py_file.name} imports/uses select() directly"
        assert ".scalar(" not in source, f"Router {py_file.name} executes .scalar() directly"
        assert ".scalars(" not in source, f"Router {py_file.name} executes .scalars() directly"


def test_services_delegate_persistence_to_repositories():
    """Layer C (Business Logic Layer) must use Layer D Repositories instead of raw select() queries."""
    services_dir = BACKEND_APP_DIR / "services"
    for py_file in services_dir.glob("*.py"):
        if py_file.name == "__init__.py":
            continue
        source = py_file.read_text(encoding="utf-8")
        assert "select(" not in source, f"Service {py_file.name} bypasses Repositories with select()"
        assert ".scalar(" not in source, f"Service {py_file.name} executes .scalar() directly"
        assert ".scalars(" not in source, f"Service {py_file.name} executes .scalars() directly"


@pytest.mark.asyncio
async def test_ai_learning_service_and_redis_fallback(client: httpx.AsyncClient):
    res = await client.post(
        "/api/auth/register",
        json={
            "email": "arch_tester@learnforge.dev",
            "full_name": "Architecture Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    headers = {"Authorization": f"Bearer {res.json()['access_token']}"}

    status_res = await client.get("/api/ai-learning/status", headers=headers)
    assert status_res.status_code == 200
    assert status_res.json()["provider_mode"] in {"structured_guide", "live_api"}

    guide_res = await client.post(
        "/api/ai-learning/study-guide",
        json={
            "domain_slug": "ai-engineering",
            "focus_question": "How should I structure async FastAPI services?",
        },
        headers=headers,
    )
    assert guide_res.status_code == 200
    guide = guide_res.json()
    assert guide["topic_title"]
    assert len(guide["key_concepts"]) >= 1
    assert len(guide["hands_on_plan"]) >= 1
    assert len(guide["interview_questions"]) >= 1
