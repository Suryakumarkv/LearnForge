"""Unified Java DSA (Striver A2Z + NeetCode 150) API endpoints."""

import uuid
from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.dsa import (
    DSAAttemptResponse,
    DSAImportProblemItem,
    DSAImportResponse,
    DSAProblemResponse,
    DSAProblemUpdateRequest,
    DSASolveRequest,
    DSAStatsResponse,
    MockInterviewResponse,
)
from app.services.dsa_service import DSAService

router = APIRouter(prefix="/api/dsa", tags=["Java DSA"])


@router.get("/problems", response_model=List[DSAProblemResponse])
def list_dsa_problems(
    topic: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    source_sheet: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    needs_url_verification: Optional[bool] = Query(default=None),
    last_attempted_after: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[DSAProblemResponse]:
    """List canonical deduplicated DSA problems with multi-facet filtering."""
    return DSAService(db).list_problems(
        current_user.id,
        topic=topic,
        difficulty=difficulty,
        source_sheet=source_sheet,
        status=status,
        search=search,
        needs_url_verification=needs_url_verification,
        last_attempted_after=last_attempted_after,
    )


@router.get("/stats", response_model=DSAStatsResponse)
def get_dsa_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAStatsResponse:
    """Return unified, sheet-independent, topic-wise, and difficulty-wise DSA statistics."""
    return DSAService(db).get_stats(current_user.id)


@router.get("/random", response_model=DSAProblemResponse)
def get_random_dsa_problem(
    topic: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    unsolved_only: bool = Query(default=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAProblemResponse:
    """Pick a random DSA problem for practice."""
    return DSAService(db).get_random_problem(
        current_user.id,
        topic=topic,
        difficulty=difficulty,
        unsolved_only=unsolved_only,
    )


@router.get("/mock-interview", response_model=MockInterviewResponse)
def generate_mock_interview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MockInterviewResponse:
    """Generate a balanced multi-topic mock interview problem set."""
    return DSAService(db).generate_mock_interview(current_user.id)


@router.get("/attempts", response_model=List[DSAAttemptResponse])
def list_dsa_attempts(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[DSAAttemptResponse]:
    """List recent DSA problem attempts."""
    return DSAService(db).list_attempts(current_user.id, limit=limit)


@router.get("/problems/{problem_id}", response_model=DSAProblemResponse)
def get_dsa_problem(
    problem_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAProblemResponse:
    """Retrieve a canonical DSA problem with sheet mappings and attempt history."""
    return DSAService(db).get_problem(current_user.id, problem_id)


@router.post("/problems/{problem_id}/solve", response_model=DSAProblemResponse)
def solve_or_attempt_problem(
    problem_id: uuid.UUID,
    payload: DSASolveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAProblemResponse:
    """Record a DSA attempt or one-click Java solution with complexity and explanation."""
    return DSAService(db).log_attempt_or_solve(current_user.id, problem_id, payload)


@router.patch("/problems/{problem_id}", response_model=DSAProblemResponse)
def update_dsa_problem(
    problem_id: uuid.UUID,
    payload: DSAProblemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAProblemResponse:
    """Update problem status, notes, complexity, or verified LeetCode URL."""
    return DSAService(db).update_problem(current_user.id, problem_id, payload)


@router.post("/import", response_model=DSAImportResponse)
def import_dsa_problems(
    items: List[DSAImportProblemItem],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAImportResponse:
    """Repeatable deduplicating importer for Striver A2Z and NeetCode problem sets."""
    return DSAService(db).import_problems(current_user.id, items)
