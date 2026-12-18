"""Spaced repetition revision service (Day 1, Day 3, Day 7, Day 14, Day 30)."""

import uuid
from datetime import timedelta
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.base import utcnow
from app.models.dsa import DSAProblem
from app.models.revision import RevisionSchedule
from app.models.roadmap import Topic
from app.schemas.planner import (
    RevisionCenterResponse,
    RevisionItemResponse,
    RevisionReviewRequest,
)
from app.services.time_utils import get_user_local_date

SPACED_INTERVALS = [1, 3, 7, 14, 30]


class RevisionService:
    """Manages spaced repetition queues and adaptive interval progression."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_revision_center(
        self, user_id: uuid.UUID, item_type: Optional[str] = None
    ) -> RevisionCenterResponse:
        today = get_user_local_date(self.db, user_id)
        stmt = select(RevisionSchedule).where(RevisionSchedule.user_id == user_id)
        if item_type:
            stmt = stmt.where(RevisionSchedule.item_type == item_type)
        items = list(self.db.scalars(stmt.order_by(RevisionSchedule.due_date.asc())))

        due_today = []
        overdue = []
        upcoming = []
        mastered = []
        weak = []

        total_reviews = 0
        total_successes = 0

        for item in items:
            total_reviews += item.review_count
            total_successes += item.success_count
            dto = RevisionItemResponse.model_validate(item)

            if item.status == "Mastered":
                mastered.append(dto)
                continue
            if item.status == "Weak" or item.last_rating == "Difficult":
                weak.append(dto)

            if item.due_date < today:
                overdue.append(dto)
            elif item.due_date == today:
                due_today.append(dto)
            else:
                upcoming.append(dto)

        success_rate = (
            round((total_successes / total_reviews) * 100, 1)
            if total_reviews > 0
            else 0.0
        )

        return RevisionCenterResponse(
            due_today=due_today,
            overdue=overdue,
            upcoming=upcoming,
            mastered=mastered,
            weak=weak,
            success_rate=success_rate,
        )

    def review_item(
        self,
        user_id: uuid.UUID,
        revision_id: uuid.UUID,
        payload: RevisionReviewRequest,
    ) -> RevisionItemResponse:
        item = self.db.scalar(
            select(RevisionSchedule).where(
                RevisionSchedule.id == revision_id,
                RevisionSchedule.user_id == user_id,
            )
        )
        if item is None:
            raise HTTPException(status_code=404, detail="Revision schedule not found.")

        today = get_user_local_date(self.db, user_id)
        now = utcnow()
        item.last_reviewed_at = now
        item.last_rating = payload.rating
        item.review_count += 1
        if payload.notes is not None:
            item.notes = payload.notes

        if payload.rating == "Easy":
            item.success_count += 1
            next_stage = item.stage_index + 1
            if next_stage >= len(SPACED_INTERVALS):
                item.stage_index = len(SPACED_INTERVALS) - 1
                item.interval_days = 30
                item.status = "Mastered"
                item.due_date = today + timedelta(days=30)
            else:
                item.stage_index = next_stage
                item.interval_days = SPACED_INTERVALS[next_stage]
                item.due_date = today + timedelta(days=item.interval_days)
                item.status = "Upcoming"
        elif payload.rating == "Moderate":
            item.success_count += 1
            item.interval_days = SPACED_INTERVALS[min(item.stage_index, len(SPACED_INTERVALS) - 1)]
            item.due_date = today + timedelta(days=item.interval_days)
            item.status = "Upcoming"
        else:  # Difficult
            item.stage_index = 0
            item.interval_days = 1
            item.due_date = today + timedelta(days=1)
            item.status = "Weak"

        # Propagate revision metadata back to linked Topic or DSAProblem
        if item.topic_id is not None:
            topic = self.db.scalar(select(Topic).where(Topic.id == item.topic_id))
            if topic is not None:
                topic.revision_status = (
                    "Mastered"
                    if item.status == "Mastered"
                    else f"Day {item.interval_days} ({payload.rating})"
                )
        if item.dsa_problem_id is not None:
            prob = self.db.scalar(select(DSAProblem).where(DSAProblem.id == item.dsa_problem_id))
            if prob is not None:
                prob.last_revision_at = now
                if item.status == "Mastered":
                    prob.status = "Mastered"
                elif payload.rating == "Difficult":
                    prob.status = "Needs Revision"
                else:
                    prob.status = "Re-solved"

        self.db.commit()
        self.db.refresh(item)
        return RevisionItemResponse.model_validate(item)
