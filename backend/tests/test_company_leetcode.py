"""Company-wise LeetCode directory, filtering, and canonical DSA solve tests."""

import httpx
import pytest


async def _register(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "Company Prep User",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_company_directory_and_question_filtering(client: httpx.AsyncClient):
    token = await _register(client, "comp1@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    dir_res = await client.get("/api/company-questions/companies?limit=20", headers=headers)
    assert dir_res.status_code == 200
    directory = dir_res.json()
    assert directory["total_companies"] == 470
    assert directory["total_unique_problems"] > 3000
    assert len(directory["items"]) == 20

    search_res = await client.get(
        "/api/company-questions/companies?search=google", headers=headers
    )
    assert search_res.status_code == 200
    google_matches = [c for c in search_res.json()["items"] if c["slug"] == "google"]
    assert len(google_matches) == 1
    assert google_matches[0]["total_questions"] > 500

    q_res = await client.get(
        "/api/company-questions/google?timeframe=30d&difficulty=Easy&limit=25",
        headers=headers,
    )
    assert q_res.status_code == 200
    payload = q_res.json()
    assert payload["company"]["name"] == "Google"
    assert payload["total_matching"] >= 1
    assert all(q["difficulty"] == "Easy" for q in payload["questions"])
    assert all("30 Days" in q["timeframes"] for q in payload["questions"])


@pytest.mark.asyncio
async def test_solving_company_question_persists_without_duplication(
    client: httpx.AsyncClient,
):
    token = await _register(client, "comp2@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # Solve canonical problem present in Striver/NeetCode ('two-sum') via Google sheet.
    solve_existing = await client.post(
        "/api/company-questions/google/problems/two-sum/solve",
        json={"outcome": "Solved", "language": "Java"},
        headers=headers,
    )
    assert solve_existing.status_code == 200
    assert solve_existing.json()["status"] == "Solved"

    # Verify Google question list reflects Solved state for Two Sum.
    g_res = await client.get(
        "/api/company-questions/google?search=Two%20Sum", headers=headers
    )
    assert g_res.status_code == 200
    two_sum_rows = [q for q in g_res.json()["questions"] if q["slug"] == "two-sum"]
    assert len(two_sum_rows) == 1
    assert two_sum_rows[0]["status"] == "Solved"

    # Verify canonical DSA problem list has no duplicate two-sum entry.
    all_dsa = (await client.get("/api/dsa/problems?search=Two%20Sum", headers=headers)).json()
    assert sum(1 for p in all_dsa if p["canonical_slug"] == "two-sum") == 1
