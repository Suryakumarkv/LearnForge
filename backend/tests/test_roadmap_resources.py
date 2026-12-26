"""Phase 2 tests: 7-phase AI Engineering Roadmap, Topic mutations, and Resource Library."""

import httpx
import pytest


async def _register_and_token(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "Roadmap Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_seeded_roadmap_and_topic_updates(client: httpx.AsyncClient):
    token = await _register_and_token(client, "roadmap@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    res = await client.get("/api/roadmaps", headers=headers)
    assert res.status_code == 200
    roadmap = res.json()
    assert roadmap["duration_months"] == 6
    assert len(roadmap["phases"]) == 7
    assert roadmap["total_topics"] == 114
    assert roadmap["completed_topics"] == 0
    assert roadmap["progress_percentage"] == 0.0

    first_phase = roadmap["phases"][0]
    assert first_phase["phase_number"] == 1
    first_topic = first_phase["modules"][0]["topics"][0]
    assert first_topic["title"] == "Python fundamentals"
    first_subtopic = first_topic["subtopics"][0]

    # Toggle subtopic
    sub_res = await client.patch(
        f"/api/topics/subtopics/{first_subtopic['id']}",
        json={"is_completed": True},
        headers=headers,
    )
    assert sub_res.status_code == 200
    assert sub_res.json()["subtopics"][0]["is_completed"] is True

    # Mark topic completed + add notes + add study minutes
    upd_res = await client.patch(
        f"/api/topics/{first_topic['id']}",
        json={
            "status": "Completed",
            "add_minutes": 45,
            "personal_notes": "Reviewed PEP 8 and venv internals.",
        },
        headers=headers,
    )
    assert upd_res.status_code == 200
    updated_topic = upd_res.json()
    assert updated_topic["status"] == "Completed"
    assert updated_topic["actual_minutes_spent"] == 45
    assert updated_topic["completed_at"] is not None

    # Verify roadmap recalculates progress from DB
    res2 = await client.get("/api/roadmaps", headers=headers)
    assert res2.status_code == 200
    assert res2.json()["completed_topics"] == 1
    assert res2.json()["progress_percentage"] > 0.0


@pytest.mark.asyncio
async def test_resource_library_seed_filter_and_crud(client: httpx.AsyncClient):
    token = await _register_and_token(client, "resources@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    list_res = await client.get("/api/resources", headers=headers)
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) >= 25
    assert any("full-stack-ai-with-python" in item["url"] for item in items)
    assert any("takeuforward.org" in item["url"] for item in items)

    # Create a custom resource
    create_res = await client.post(
        "/api/resources",
        json={
            "title": "PostgreSQL pgvector Docs",
            "url": "https://github.com/pgvector/pgvector",
            "platform": "GitHub",
            "resource_type": "GitHub repository",
            "notes": "Vector similarity extension for Postgres",
        },
        headers=headers,
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["url_verified"] is True

    # Bookmark & rate
    patch_res = await client.patch(
        f"/api/resources/{created['id']}",
        json={"is_bookmarked": True, "personal_rating": 5, "completion_status": "Completed"},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["is_bookmarked"] is True
    assert patch_res.json()["personal_rating"] == 5

    # Filter bookmarked
    bm_res = await client.get("/api/resources?bookmarked=true", headers=headers)
    assert bm_res.status_code == 200
    assert len(bm_res.json()) == 1


@pytest.mark.asyncio
async def test_all_engineering_domain_roadmaps(client: httpx.AsyncClient):
    token = await _register_and_token(client, "domains@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    dom_res = await client.get("/api/roadmaps/domains", headers=headers)
    assert dom_res.status_code == 200
    domains = dom_res.json()
    slugs = {d["domain_slug"] for d in domains}
    assert len(domains) == 12
    assert {
        "ai-engineering",
        "backend-engineering",
        "frontend-fullstack",
        "data-engineering",
        "devops-cloud-sre",
        "system-design",
        "mobile-engineering",
        "cybersecurity",
        "dsa-interview-prep",
        "qa-sdet",
        "embedded-systems",
        "behavioral-interviews",
    }.issubset(slugs)

    be_res = await client.get("/api/roadmaps?domain=backend-engineering", headers=headers)
    assert be_res.status_code == 200
    be = be_res.json()
    assert be["domain_slug"] == "backend-engineering"
    assert be["total_topics"] >= 8
    assert len(be["phases"]) >= 3

    # Resource filtering by domain
    be_resources = (
        await client.get("/api/resources?domain=backend-engineering", headers=headers)
    ).json()
    assert len(be_resources) >= 4
    assert all(r["domain_slug"] == "backend-engineering" for r in be_resources)

    # Guest instant access creates a full 12-domain workspace
    guest_res = await client.post("/api/auth/guest")
    assert guest_res.status_code == 201
    guest_token = guest_res.json()["access_token"]
    guest_domains = (
        await client.get(
            "/api/roadmaps/domains",
            headers={"Authorization": f"Bearer {guest_token}"},
        )
    ).json()
    assert len(guest_domains) == 12


@pytest.mark.asyncio
async def test_resources_have_exact_playlists_and_upgrade_legacy_urls(
    client: httpx.AsyncClient, db_session
):
    import uuid
    from sqlalchemy import select
    from app.models.resource import LearningResource

    token = await _register_and_token(client, "ytcheck@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}
    items = (await client.get("/api/resources", headers=headers)).json()
    assert len(items) >= 35

    yt_items = [i for i in items if i["platform"] == "YouTube"]
    assert len(yt_items) >= 15
    for yt in yt_items:
        assert "youtube.com/@" not in yt["url"], f"Found channel URL instead of playlist/video: {yt['url']}"
        assert ("/playlist?list=" in yt["url"]) or ("/watch?v=" in yt["url"])
        assert len(yt["notes"].strip()) >= 25

    # Simulate an existing user row with a legacy @channel URL + bookmark and verify non-destructive upgrade
    sample_id = yt_items[0]["id"]
    row = db_session.scalar(
        select(LearningResource).where(LearningResource.id == uuid.UUID(sample_id))
    )
    row.url = "https://www.youtube.com/@JeffSu"
    row.is_bookmarked = True
    db_session.commit()

    # Reading /api/resources triggers auto-upgrade while preserving bookmark
    after_items = (await client.get("/api/resources", headers=headers)).json()
    upgraded = next(i for i in after_items if i["id"] == sample_id)
    assert "youtube.com/@" not in upgraded["url"]
    assert upgraded["is_bookmarked"] is True
    assert "STAR" in upgraded["notes"] or "Videos" in upgraded["notes"]


@pytest.mark.asyncio
async def test_duplicate_roadmaps_and_resources_self_heal(
    client: httpx.AsyncClient, db_session
):
    from sqlalchemy import select
    from app.models.resource import LearningResource
    from app.models.roadmap import Roadmap
    from app.models.user import User

    token = await _register_and_token(client, "dedup_heal@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}
    assert (await client.get("/api/roadmaps/domains", headers=headers)).status_code == 200

    user = db_session.scalar(select(User).where(User.email == "dedup_heal@learnforge.dev"))
    assert user is not None

    # Verify every domain phase across all roadmaps has syllabus topics & resources
    sd = (await client.get("/api/roadmaps?domain=system-design", headers=headers)).json()
    assert len(sd["phases"]) == 3
    assert sd["total_topics"] >= 12
    for ph in sd["phases"]:
        ph_res = (await client.get(f"/api/resources?phase_id={ph['id']}", headers=headers)).json()
        assert len(ph_res) >= 2, f"System design phase {ph['phase_number']} missing resources"

    # Inject duplicate backend-engineering roadmap + duplicate playlist rows
    db_session.add(
        Roadmap(
            user_id=user.id,
            domain_slug="backend-engineering",
            title="Duplicate Backend Roadmap",
            target_role="Backend Engineer",
            description="Duplicate",
            duration_months=6,
        )
    )
    sample_res = db_session.scalar(
        select(LearningResource).where(LearningResource.user_id == user.id)
    )
    assert sample_res is not None
    db_session.add(
        LearningResource(
            user_id=user.id,
            phase_id=sample_res.phase_id,
            title=sample_res.title,
            url=sample_res.url,
            platform=sample_res.platform,
            resource_type=sample_res.resource_type,
        )
    )
    db_session.commit()

    # Listing domains automatically heals duplicates down to 12 unique domains & unique resources
    domains = (await client.get("/api/roadmaps/domains", headers=headers)).json()
    assert len(domains) == 12
    assert sum(1 for d in domains if d["domain_slug"] == "backend-engineering") == 1

    res_items = (await client.get("/api/resources", headers=headers)).json()
    matching = [
        r for r in res_items if r["phase_id"] == (str(sample_res.phase_id) if sample_res.phase_id else None)
        and r["url"].rstrip("/") == sample_res.url.rstrip("/")
    ]
    assert len(matching) == 1
