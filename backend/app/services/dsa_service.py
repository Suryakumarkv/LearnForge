"""Service layer for Unified Java DSA tracking, deduplication, attempts, and stats."""

import random
import uuid
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.base import utcnow
from app.models.dsa import DSAAttempt, DSAProblem, DSAProblemSourceMapping
from app.models.revision import RevisionSchedule
from app.schemas.dsa import (
    DSAAttemptResponse,
    DSADifficultyStat,
    DSAImportProblemItem,
    DSAImportResponse,
    DSAProblemResponse,
    DSAProblemUpdateRequest,
    DSASheetStat,
    DSASolveRequest,
    DSAStatsResponse,
    DSATopicStat,
    MockInterviewResponse,
)
from app.seeds.dsa_data import DSA_TOPICS
from app.seeds.dsa_importer import import_dsa_records, seed_dsa_problems
from app.services.time_utils import get_user_local_date

SOLVED_STATUSES = {"Solved", "Re-solved", "Mastered"}


class DSAService:
    """Manages canonical DSA problems, source sheet progress, attempts, and practice modes."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def _ensure_seeded(self, user_id: uuid.UUID) -> None:
        first = self.db.scalar(
            select(DSAProblem.id).where(DSAProblem.user_id == user_id).limit(1)
        )
        if first is None:
            seed_dsa_problems(self.db, user_id)

    def list_problems(
        self,
        user_id: uuid.UUID,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
        source_sheet: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        needs_url_verification: Optional[bool] = None,
        last_attempted_after: Optional[date] = None,
    ) -> List[DSAProblemResponse]:
        self._ensure_seeded(user_id)
        stmt = (
            select(DSAProblem)
            .where(DSAProblem.user_id == user_id)
            .options(
                selectinload(DSAProblem.source_mappings),
                selectinload(DSAProblem.attempts),
            )
        )
        if topic:
            stmt = stmt.where(DSAProblem.topic == topic)
        if difficulty:
            stmt = stmt.where(DSAProblem.difficulty == difficulty)
        if status:
            stmt = stmt.where(DSAProblem.status == status)
        if needs_url_verification is not None:
            stmt = stmt.where(DSAProblem.needs_url_verification == needs_url_verification)
        if search:
            like = f"%{search.strip()}%"
            stmt = stmt.where(
                DSAProblem.title.ilike(like)
                | DSAProblem.topic.ilike(like)
                | DSAProblem.subtopic.ilike(like)
            )
        if last_attempted_after is not None:
            dt = datetime.combine(last_attempted_after, datetime.min.time())
            stmt = stmt.where(DSAProblem.last_attempted_at >= dt)
        if source_sheet:
            stmt = stmt.join(DSAProblemSourceMapping).where(
                DSAProblemSourceMapping.source_sheet == source_sheet
            )

        stmt = stmt.order_by(DSAProblem.topic.asc(), DSAProblem.leetcode_number.asc().nulls_last(), DSAProblem.title.asc())
        problems = list(self.db.scalars(stmt).unique())
        return [DSAProblemResponse.model_validate(p) for p in problems]

    def get_problem(self, user_id: uuid.UUID, problem_id: uuid.UUID) -> DSAProblemResponse:
        problem = self.db.scalar(
            select(DSAProblem)
            .where(DSAProblem.id == problem_id, DSAProblem.user_id == user_id)
            .options(
                selectinload(DSAProblem.source_mappings),
                selectinload(DSAProblem.attempts),
            )
        )
        if problem is None:
            raise HTTPException(status_code=404, detail="DSA problem not found.")
        return DSAProblemResponse.model_validate(problem)

    def log_attempt_or_solve(
        self,
        user_id: uuid.UUID,
        problem_id: uuid.UUID,
        payload: DSASolveRequest,
    ) -> DSAProblemResponse:
        problem = self.db.scalar(
            select(DSAProblem)
            .where(DSAProblem.id == problem_id, DSAProblem.user_id == user_id)
            .options(
                selectinload(DSAProblem.source_mappings),
                selectinload(DSAProblem.attempts),
            )
        )
        if problem is None:
            raise HTTPException(status_code=404, detail="DSA problem not found.")

        now = utcnow()
        attempt = DSAAttempt(
            problem_id=problem.id,
            user_id=user_id,
            language=payload.language,
            outcome=payload.outcome,
            time_taken_minutes=payload.time_taken_minutes,
            time_complexity=payload.time_complexity,
            space_complexity=payload.space_complexity,
            solution_explanation=payload.solution_explanation,
            code_snippet=payload.code_snippet,
            confidence_score=payload.confidence_score,
        )
        self.db.add(attempt)

        problem.attempt_count += 1
        problem.last_attempted_at = now
        problem.preferred_language = payload.language
        problem.confidence_score = payload.confidence_score

        if payload.time_complexity:
            problem.time_complexity = payload.time_complexity
        if payload.space_complexity:
            problem.space_complexity = payload.space_complexity
        if payload.solution_explanation:
            problem.java_solution_notes = payload.solution_explanation
        if payload.github_commit_ref:
            problem.github_commit_ref = payload.github_commit_ref

        if payload.outcome in {"Solved", "Re-solved"}:
            if problem.status in SOLVED_STATUSES and payload.outcome == "Re-solved":
                problem.status = "Re-solved"
                problem.last_revision_at = now
            else:
                problem.status = payload.outcome
            for mapping in problem.source_mappings:
                mapping.is_completed_in_sheet = True
            self._ensure_dsa_revision(user_id, problem)
        else:
            if problem.status == "Not Started":
                problem.status = "Attempted"

        self.db.commit()
        return self.get_problem(user_id, problem.id)

    def update_problem(
        self,
        user_id: uuid.UUID,
        problem_id: uuid.UUID,
        payload: DSAProblemUpdateRequest,
    ) -> DSAProblemResponse:
        problem = self.db.scalar(
            select(DSAProblem)
            .where(DSAProblem.id == problem_id, DSAProblem.user_id == user_id)
            .options(selectinload(DSAProblem.source_mappings))
        )
        if problem is None:
            raise HTTPException(status_code=404, detail="DSA problem not found.")

        if payload.status is not None:
            problem.status = payload.status
            solved = payload.status in SOLVED_STATUSES
            for mapping in problem.source_mappings:
                mapping.is_completed_in_sheet = solved
            if solved:
                self._ensure_dsa_revision(user_id, problem)
        if payload.preferred_language is not None:
            problem.preferred_language = payload.preferred_language
        if payload.java_solution_notes is not None:
            problem.java_solution_notes = payload.java_solution_notes
        if payload.time_complexity is not None:
            problem.time_complexity = payload.time_complexity
        if payload.space_complexity is not None:
            problem.space_complexity = payload.space_complexity
        if payload.confidence_score is not None:
            problem.confidence_score = payload.confidence_score
        if payload.personal_notes is not None:
            problem.personal_notes = payload.personal_notes
        if payload.github_commit_ref is not None:
            problem.github_commit_ref = payload.github_commit_ref
        if payload.leetcode_url is not None:
            problem.leetcode_url = payload.leetcode_url
        if payload.needs_url_verification is not None:
            problem.needs_url_verification = payload.needs_url_verification

        self.db.commit()
        return self.get_problem(user_id, problem.id)

    def list_attempts(self, user_id: uuid.UUID, limit: int = 50) -> List[DSAAttemptResponse]:
        stmt = (
            select(DSAAttempt)
            .where(DSAAttempt.user_id == user_id)
            .order_by(DSAAttempt.created_at.desc())
            .limit(limit)
        )
        return [DSAAttemptResponse.model_validate(a) for a in self.db.scalars(stmt)]

    def get_stats(self, user_id: uuid.UUID) -> DSAStatsResponse:
        self._ensure_seeded(user_id)
        problems = list(
            self.db.scalars(
                select(DSAProblem)
                .where(DSAProblem.user_id == user_id)
                .options(selectinload(DSAProblem.source_mappings))
            )
        )

        total = len(problems)
        solved = sum(1 for p in problems if p.status in SOLVED_STATUSES)
        total_attempts = sum(p.attempt_count for p in problems)
        needs_verify = sum(1 for p in problems if p.needs_url_verification)

        # Sheet stats (independent tracking)
        sheet_meta = {"striver_a2z": "Striver A2Z", "neetcode_150": "NeetCode 150"}
        sheet_totals: Dict[str, int] = {k: 0 for k in sheet_meta}
        sheet_solved: Dict[str, int] = {k: 0 for k in sheet_meta}
        for p in problems:
            is_solved = p.status in SOLVED_STATUSES
            for m in p.source_mappings:
                if m.source_sheet in sheet_totals:
                    sheet_totals[m.source_sheet] += 1
                    if is_solved or m.is_completed_in_sheet:
                        sheet_solved[m.source_sheet] += 1

        sheets = [
            DSASheetStat(
                sheet=key,
                label=label,
                total=sheet_totals[key],
                solved=sheet_solved[key],
                percentage=round((sheet_solved[key] / sheet_totals[key]) * 100, 1)
                if sheet_totals[key] > 0
                else 0.0,
            )
            for key, label in sheet_meta.items()
        ]

        # Topic-wise across all 26 topics
        topic_totals: Dict[str, int] = {t: 0 for t in DSA_TOPICS}
        topic_solved: Dict[str, int] = {t: 0 for t in DSA_TOPICS}
        for p in problems:
            topic_totals.setdefault(p.topic, 0)
            topic_solved.setdefault(p.topic, 0)
            topic_totals[p.topic] += 1
            if p.status in SOLVED_STATUSES:
                topic_solved[p.topic] += 1

        topics = [
            DSATopicStat(
                topic=t,
                total=topic_totals.get(t, 0),
                solved=topic_solved.get(t, 0),
                percentage=round((topic_solved.get(t, 0) / topic_totals[t]) * 100, 1)
                if topic_totals.get(t, 0) > 0
                else 0.0,
            )
            for t in DSA_TOPICS
        ]

        # Difficulty-wise
        difficulties = []
        for diff in ("Easy", "Medium", "Hard"):
            d_total = sum(1 for p in problems if p.difficulty == diff)
            d_solved = sum(
                1 for p in problems if p.difficulty == diff and p.status in SOLVED_STATUSES
            )
            difficulties.append(
                DSADifficultyStat(
                    difficulty=diff,
                    total=d_total,
                    solved=d_solved,
                    percentage=round((d_solved / d_total) * 100, 1) if d_total > 0 else 0.0,
                )
            )

        return DSAStatsResponse(
            total_problems=total,
            solved_problems=solved,
            remaining_problems=total - solved,
            completion_percentage=round((solved / total) * 100, 1) if total > 0 else 0.0,
            total_attempts=total_attempts,
            needs_verification_count=needs_verify,
            sheets=sheets,
            topics=topics,
            difficulties=difficulties,
        )

    def get_random_problem(
        self,
        user_id: uuid.UUID,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
        unsolved_only: bool = True,
    ) -> DSAProblemResponse:
        self._ensure_seeded(user_id)
        stmt = (
            select(DSAProblem)
            .where(DSAProblem.user_id == user_id)
            .options(selectinload(DSAProblem.source_mappings))
        )
        if topic:
            stmt = stmt.where(DSAProblem.topic == topic)
        if difficulty:
            stmt = stmt.where(DSAProblem.difficulty == difficulty)
        candidates = list(self.db.scalars(stmt))
        if unsolved_only:
            unsolved = [p for p in candidates if p.status not in SOLVED_STATUSES]
            if unsolved:
                candidates = unsolved
        if not candidates:
            raise HTTPException(status_code=404, detail="No matching DSA problems found.")
        return DSAProblemResponse.model_validate(random.choice(candidates))

    def generate_mock_interview(self, user_id: uuid.UUID) -> MockInterviewResponse:
        self._ensure_seeded(user_id)
        all_problems = list(
            self.db.scalars(
                select(DSAProblem)
                .where(DSAProblem.user_id == user_id)
                .options(selectinload(DSAProblem.source_mappings))
            )
        )
        if not all_problems:
            raise HTTPException(status_code=404, detail="No DSA problems available.")

        mediums = [p for p in all_problems if p.difficulty == "Medium"]
        hards = [p for p in all_problems if p.difficulty == "Hard"]
        easies = [p for p in all_problems if p.difficulty == "Easy"]

        selected: List[DSAProblemResponse] = []
        used_topics = set()

        for pool in (easies, mediums, hards):
            filtered = [p for p in pool if p.topic not in used_topics] or pool
            if filtered:
                pick = random.choice(filtered)
                selected.append(DSAProblemResponse.model_validate(pick))
                used_topics.add(pick.topic)

        return MockInterviewResponse(
            duration_minutes=45,
            focus_topics=sorted(used_topics),
            problems=selected,
        )

    def import_problems(
        self,
        user_id: uuid.UUID,
        items: List[DSAImportProblemItem],
    ) -> DSAImportResponse:
        records = [item.model_dump() for item in items]
        created, deduped, mappings = import_dsa_records(self.db, user_id, records)
        return DSAImportResponse(
            created_problems=created,
            deduplicated_existing=deduped,
            mappings_added=mappings,
        )

    def _ensure_dsa_revision(self, user_id: uuid.UUID, problem: DSAProblem) -> None:
        existing = self.db.scalar(
            select(RevisionSchedule).where(
                RevisionSchedule.user_id == user_id,
                RevisionSchedule.dsa_problem_id == problem.id,
            )
        )
        if existing is None:
            self.db.add(
                RevisionSchedule(
                    user_id=user_id,
                    item_type="dsa",
                    dsa_problem_id=problem.id,
                    title=problem.title,
                    stage_index=0,
                    interval_days=1,
                    due_date=get_user_local_date(self.db, user_id) + timedelta(days=1),
                    status="Upcoming",
                )
            )
