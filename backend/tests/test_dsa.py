"""Phase 3 tests: Striver A2Z + NeetCode 150 deduplication, stats, solving, and practice modes."""

import httpx
import pytest


async def _get_token(client: httpx.AsyncClient, email: str) -> str:
    res = await client.post(
        "/api/auth/register",
        json={
            "email": email,
            "full_name": "DSA Tester",
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_dsa_deduplication_and_independent_sheet_progress(client: httpx.AsyncClient):
    token = await _get_token(client, "dsa1@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # List all canonical problems
    list_res = await client.get("/api/dsa/problems", headers=headers)
    assert list_res.status_code == 200
    problems = list_res.json()
    assert len(problems) >= 60

    # Verify Two Sum exists only once and has BOTH sheet mappings
    two_sums = [p for p in problems if p["canonical_slug"] == "two-sum"]
    assert len(two_sums) == 1
    two_sum = two_sums[0]
    sheets = {m["source_sheet"] for m in two_sum["source_mappings"]}
    assert sheets == {"striver_a2z", "neetcode_150"}

    # Verify unmapped LeetCode problem is flagged instead of inventing a URL
    book_alloc = [p for p in problems if p["canonical_slug"] == "striver-book-allocation"][0]
    assert book_alloc["needs_url_verification"] is True
    assert book_alloc["leetcode_url"] == ""

    # Stats check: all 26 topics and both sheets (including all 369 Striver repo problems)
    stats_res = await client.get("/api/dsa/stats", headers=headers)
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert len(stats["topics"]) == 26
    sheet_map = {s["sheet"]: s for s in stats["sheets"]}
    assert set(sheet_map.keys()) == {"striver_a2z", "neetcode_150"}
    assert sheet_map["striver_a2z"]["total"] >= 450

    # One-click / detailed Java solve
    solve_res = await client.post(
        f"/api/dsa/problems/{two_sum['id']}/solve",
        json={
            "language": "Java",
            "outcome": "Solved",
            "time_taken_minutes": 18,
            "time_complexity": "O(n)",
            "space_complexity": "O(n)",
            "solution_explanation": "Single-pass HashMap storing value -> index complement.",
            "confidence_score": 5,
        },
        headers=headers,
    )
    assert solve_res.status_code == 200
    solved_problem = solve_res.json()
    assert solved_problem["status"] == "Solved"
    assert solved_problem["attempt_count"] == 1
    assert solved_problem["preferred_language"] == "Java"
    assert all(m["is_completed_in_sheet"] for m in solved_problem["source_mappings"])

    # Stats reflect solve on BOTH sheets
    stats2 = (await client.get("/api/dsa/stats", headers=headers)).json()
    assert stats2["solved_problems"] == 1
    assert all(s["solved"] == 1 for s in stats2["sheets"])


@pytest.mark.asyncio
async def test_dsa_import_dedup_random_and_mock_interview(client: httpx.AsyncClient):
    token = await _get_token(client, "dsa2@learnforge.dev")
    headers = {"Authorization": f"Bearer {token}"}

    # Re-importing Two Sum for striver_a2z must not create a duplicate
    imp_res = await client.post(
        "/api/dsa/import",
        json=[
            {
                "title": "Two Sum",
                "slug": "two-sum",
                "lc": 1,
                "difficulty": "Easy",
                "topic": "Arrays and Hashing",
                "sheets": [{"sheet": "striver_a2z", "section": "Arrays", "step": "3.2"}],
            }
        ],
        headers=headers,
    )
    assert imp_res.status_code == 200
    assert imp_res.json()["created_problems"] == 0
    assert imp_res.json()["deduplicated_existing"] == 1

    # Random problem & Mock interview
    rand_res = await client.get("/api/dsa/random?difficulty=Medium", headers=headers)
    assert rand_res.status_code == 200
    assert rand_res.json()["difficulty"] == "Medium"

    mock_res = await client.get("/api/dsa/mock-interview", headers=headers)
    assert mock_res.status_code == 200
    mock_body = mock_res.json()
    assert mock_body["duration_minutes"] == 45
    assert len(mock_body["problems"]) >= 2
