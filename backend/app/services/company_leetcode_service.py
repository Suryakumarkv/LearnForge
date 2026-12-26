"""Business Logic Layer: Company-Wise LeetCode Questions Service."""

import uuid
from typing import Dict, List, Optional
from urllib.parse import quote_plus

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.dsa import DSAProblem
from app.repositories.company_leetcode_repository import CompanyLeetCodeRepository
from app.repositories.dsa_repository import DSARepository
from app.schemas.company_leetcode import (
    CompanyDirectoryResponse,
    CompanyQuestionItem,
    CompanyQuestionSolveRequest,
    CompanyQuestionsResponse,
    CompanySummaryItem,
)
from app.schemas.dsa import DSAProblemResponse, DSASolveRequest
from app.services.dsa_service import DSAService, SOLVED_STATUSES

TIMEFRAME_FLAG_MAP = {
    "30d": 1,
    "3m": 2,
    "6m": 4,
    "older": 8,
}

TOPIC_TAG_TO_CANONICAL = {
    "array": "Arrays and Hashing",
    "hash table": "Arrays and Hashing",
    "string": "Arrays and Hashing",
    "two pointers": "Two Pointers",
    "sliding window": "Sliding Window",
    "prefix sum": "Prefix Sum",
    "binary search": "Binary Search",
    "sorting": "Sorting",
    "recursion": "Recursion",
    "backtracking": "Backtracking",
    "linked list": "Linked Lists",
    "doubly-linked list": "Linked Lists",
    "stack": "Stacks",
    "queue": "Queues",
    "monotonic stack": "Monotonic Stack",
    "tree": "Binary Trees",
    "binary tree": "Binary Trees",
    "binary search tree": "Binary Search Trees",
    "heap (priority queue)": "Heaps and Priority Queues",
    "greedy": "Greedy Algorithms",
    "intervals": "Intervals",
    "graph": "Graphs",
    "breadth-first search": "BFS",
    "depth-first search": "DFS",
    "topological sort": "Topological Sorting",
    "union find": "Union Find",
    "trie": "Tries",
    "dynamic programming": "Dynamic Programming",
    "bit manipulation": "Bit Manipulation",
    "shortest path": "Advanced Graph Algorithms",
}


def _decode_timeframes(mask: int) -> List[str]:
    labels: List[str] = []
    if mask & 1:
        labels.append("30 Days")
    if mask & 2:
        labels.append("3 Months")
    if mask & 4:
        labels.append("6 Months")
    if mask & 8:
        labels.append("> 6 Months")
    return labels


def _map_topics_to_dsa_category(topics: List[str]) -> str:
    for tag in topics:
        mapped = TOPIC_TAG_TO_CANONICAL.get(tag.strip().lower())
        if mapped:
            return mapped
    return topics[0] if topics else "Arrays and Hashing"


class CompanyLeetCodeService:
    """Serves company-tagged LeetCode question lists merged with user's DSA progress."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.catalog_repo = CompanyLeetCodeRepository()
        self.dsa_repo = DSARepository(db)

    def _to_company_summary(
        self,
        comp: Dict,
        problems_catalog: List[Dict],
        user_slug_map: Dict[str, DSAProblem],
    ) -> CompanySummaryItem:
        solved_count = 0
        for item in comp["items"]:
            p_slug = problems_catalog[item[0]]["s"]
            existing = user_slug_map.get(p_slug)
            if existing is not None and existing.status in SOLVED_STATUSES:
                solved_count += 1
        return CompanySummaryItem(
            slug=comp["slug"],
            name=comp["name"],
            total_questions=comp["total"],
            easy_count=comp["easy"],
            medium_count=comp["medium"],
            hard_count=comp["hard"],
            solved_count=solved_count,
            count_30d=comp.get("c30d", 0),
            count_3m=comp.get("c3m", 0),
            count_6m=comp.get("c6m", 0),
            count_more_than_6m=comp.get("cgt6m", 0),
        )

    def list_companies(
        self,
        user_id: uuid.UUID,
        search: Optional[str] = None,
        limit: int = 60,
        offset: int = 0,
    ) -> CompanyDirectoryResponse:
        total_companies, total_unique = self.catalog_repo.get_catalog_stats()
        filtered_count, companies = self.catalog_repo.list_companies(
            search=search, limit=limit, offset=offset
        )
        problems_catalog = self.catalog_repo.get_problems_list()
        user_slug_map = self.dsa_repo.list_problems_by_slug_map(user_id)

        items = [
            self._to_company_summary(comp, problems_catalog, user_slug_map)
            for comp in companies
        ]
        return CompanyDirectoryResponse(
            total_companies=total_companies,
            filtered_companies=filtered_count,
            total_unique_problems=total_unique,
            items=items,
        )

    def get_company_questions(
        self,
        user_id: uuid.UUID,
        company_slug: str,
        timeframe: str = "all",
        difficulty: Optional[str] = None,
        topic: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> CompanyQuestionsResponse:
        comp = self.catalog_repo.get_company(company_slug)
        if comp is None:
            raise HTTPException(status_code=404, detail="Company not found in catalog.")

        problems_catalog = self.catalog_repo.get_problems_list()
        user_slug_map = self.dsa_repo.list_problems_by_slug_map(user_id)
        summary = self._to_company_summary(comp, problems_catalog, user_slug_map)

        tf_bit = TIMEFRAME_FLAG_MAP.get(timeframe.strip().lower(), 0)
        q_norm = search.strip().lower() if search and search.strip() else ""
        diff_norm = difficulty.strip().lower() if difficulty and difficulty.strip() else ""
        topic_norm = topic.strip().lower() if topic and topic.strip() else ""
        status_norm = status.strip().lower() if status and status.strip() else ""

        available_topics_set = set()
        matched: List[CompanyQuestionItem] = []

        for row in comp["items"]:
            p_idx, freq, acc_rate, tf_mask = row
            prob = problems_catalog[p_idx]
            for tp in prob["tp"]:
                available_topics_set.add(tp)

            if tf_bit and not (tf_mask & tf_bit):
                continue
            if diff_norm and prob["d"].lower() != diff_norm:
                continue
            if topic_norm and not any(t.lower() == topic_norm for t in prob["tp"]):
                continue
            if q_norm:
                hay = f"{prob['t']} {' '.join(prob['tp'])}".lower()
                if q_norm not in hay:
                    continue

            user_prob = user_slug_map.get(prob["s"])
            prob_status = user_prob.status if user_prob is not None else "Not Started"
            if status_norm and prob_status.lower() != status_norm:
                continue

            yt_url = (
                user_prob.youtube_url
                if user_prob is not None and user_prob.youtube_url
                else f"https://www.youtube.com/results?search_query={quote_plus(prob['t'] + ' leetcode NeetCode Striver')}"
            )

            matched.append(
                CompanyQuestionItem(
                    slug=prob["s"],
                    title=prob["t"],
                    leetcode_url=prob["u"],
                    difficulty=prob["d"],
                    frequency=freq,
                    acceptance_rate=acc_rate,
                    topics=prob["tp"],
                    timeframes=_decode_timeframes(tf_mask),
                    status=prob_status,
                    dsa_problem_id=user_prob.id if user_prob is not None else None,
                    preferred_language=(
                        user_prob.preferred_language if user_prob is not None else "Java"
                    ),
                    attempt_count=user_prob.attempt_count if user_prob is not None else 0,
                    youtube_url=yt_url,
                )
            )

        return CompanyQuestionsResponse(
            company=summary,
            total_matching=len(matched),
            available_topics=sorted(available_topics_set),
            questions=matched[offset : offset + limit],
        )

    def solve_company_question(
        self,
        user_id: uuid.UUID,
        company_slug: str,
        problem_slug: str,
        payload: CompanyQuestionSolveRequest,
    ) -> DSAProblemResponse:
        comp = self.catalog_repo.get_company(company_slug)
        if comp is None:
            raise HTTPException(status_code=404, detail="Company not found in catalog.")

        prob = self.catalog_repo.get_problem_by_slug(problem_slug)
        if prob is None:
            raise HTTPException(status_code=404, detail="LeetCode problem not found in catalog.")

        dsa_service = DSAService(self.db)
        dsa_service._ensure_seeded(user_id)

        existing = self.dsa_repo.get_problem_by_slug(user_id, prob["s"])
        if existing is None:
            existing = DSAProblem(
                user_id=user_id,
                canonical_slug=prob["s"],
                title=prob["t"],
                leetcode_url=prob["u"],
                needs_url_verification=False,
                difficulty=prob["d"],
                topic=_map_topics_to_dsa_category(prob["tp"]),
                subtopic=f"Company: {comp['name']}",
                youtube_url=f"https://www.youtube.com/results?search_query={quote_plus(prob['t'] + ' leetcode NeetCode Striver')}",
                youtube_channel="NeetCode / Striver Search",
                status="Not Started",
                preferred_language=payload.language,
            )
            self.dsa_repo.add_problem(existing)
            self.db.flush()

        solve_req = DSASolveRequest(
            outcome=payload.outcome,
            language=payload.language,
            time_taken_minutes=payload.time_taken_minutes,
            time_complexity=payload.time_complexity,
            space_complexity=payload.space_complexity,
            solution_explanation=payload.solution_explanation,
            confidence_score=4 if payload.outcome in {"Solved", "Re-solved"} else 2,
        )
        return dsa_service.log_attempt_or_solve(user_id, existing.id, solve_req)
