"""Data access repository for DSA problems, source sheet mappings, and attempts."""

import uuid
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.dsa import DSAAttempt, DSAProblem, DSAProblemSourceMapping


class DSARepository:
    """Encapsulates all SQLAlchemy persistence operations for Java DSA tracking."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def has_problems(self, user_id: uuid.UUID) -> bool:
        return (
            self.db.scalar(
                select(DSAProblem.id).where(DSAProblem.user_id == user_id).limit(1)
            )
            is not None
        )

    def list_problems(
        self,
        user_id: uuid.UUID,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
        source_sheet: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        needs_url_verification: Optional[bool] = None,
        last_attempted_after_dt: Optional[datetime] = None,
    ) -> List[DSAProblem]:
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
        if last_attempted_after_dt is not None:
            stmt = stmt.where(DSAProblem.last_attempted_at >= last_attempted_after_dt)
        if source_sheet:
            stmt = stmt.join(DSAProblemSourceMapping).where(
                DSAProblemSourceMapping.source_sheet == source_sheet
            )

        stmt = stmt.order_by(
            DSAProblem.topic.asc(),
            DSAProblem.leetcode_number.asc().nulls_last(),
            DSAProblem.title.asc(),
        )
        return list(self.db.scalars(stmt.execution_options(populate_existing=True)).unique())

    def list_all_with_mappings(self, user_id: uuid.UUID) -> List[DSAProblem]:
        return list(
            self.db.scalars(
                select(DSAProblem)
                .where(DSAProblem.user_id == user_id)
                .options(selectinload(DSAProblem.source_mappings))
                .execution_options(populate_existing=True)
            )
        )

    def list_pending_recommendations(
        self,
        user_id: uuid.UUID,
        solved_statuses: List[str],
        limit: int = 2,
    ) -> List[DSAProblem]:
        return list(
            self.db.scalars(
                select(DSAProblem)
                .where(
                    DSAProblem.user_id == user_id,
                    DSAProblem.status.notin_(solved_statuses),
                )
                .options(selectinload(DSAProblem.source_mappings))
                .order_by(
                    DSAProblem.attempt_count.asc(),
                    DSAProblem.leetcode_number.asc().nulls_last(),
                )
                .limit(limit)
            )
        )

    def get_problem_by_id(
        self, user_id: uuid.UUID, problem_id: uuid.UUID
    ) -> Optional[DSAProblem]:
        return self.db.scalar(
            select(DSAProblem)
            .where(DSAProblem.id == problem_id, DSAProblem.user_id == user_id)
            .options(
                selectinload(DSAProblem.source_mappings),
                selectinload(DSAProblem.attempts),
            )
            .execution_options(populate_existing=True)
        )

    def add_attempt(self, attempt: DSAAttempt) -> DSAAttempt:
        self.db.add(attempt)
        return attempt

    def list_attempts(self, user_id: uuid.UUID, limit: int = 50) -> List[DSAAttempt]:
        return list(
            self.db.scalars(
                select(DSAAttempt)
                .where(DSAAttempt.user_id == user_id)
                .order_by(DSAAttempt.created_at.desc())
                .limit(limit)
            )
        )

    def get_problem_by_slug(
        self, user_id: uuid.UUID, canonical_slug: str
    ) -> Optional[DSAProblem]:
        return self.db.scalar(
            select(DSAProblem)
            .where(
                DSAProblem.user_id == user_id,
                DSAProblem.canonical_slug == canonical_slug,
            )
            .options(
                selectinload(DSAProblem.source_mappings),
                selectinload(DSAProblem.attempts),
            )
        )

    def list_problems_by_slug_map(self, user_id: uuid.UUID) -> Dict[str, DSAProblem]:
        rows = list(
            self.db.scalars(
                select(DSAProblem).where(DSAProblem.user_id == user_id)
            )
        )
        return {row.canonical_slug: row for row in rows}

    def add_problem(self, problem: DSAProblem) -> DSAProblem:
        self.db.add(problem)
        return problem
