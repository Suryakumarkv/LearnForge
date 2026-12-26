"""API Layer: Company-Wise LeetCode Questions Router."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.company_leetcode import (
    CompanyDirectoryResponse,
    CompanyQuestionSolveRequest,
    CompanyQuestionsResponse,
)
from app.schemas.dsa import DSAProblemResponse
from app.services.company_leetcode_service import CompanyLeetCodeService

router = APIRouter(prefix="/api/company-questions", tags=["Company LeetCode"])


@router.get("/companies", response_model=CompanyDirectoryResponse)
def list_company_directory(
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=60, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompanyDirectoryResponse:
    """List companies with LeetCode problem counts and user solved progress."""
    return CompanyLeetCodeService(db).list_companies(
        current_user.id, search=search, limit=limit, offset=offset
    )


@router.get("/{company_slug}", response_model=CompanyQuestionsResponse)
def get_company_questions(
    company_slug: str,
    timeframe: str = Query(default="all"),
    difficulty: Optional[str] = Query(default=None),
    topic: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompanyQuestionsResponse:
    """Fetch company-specific LeetCode problems filtered by timeframe, difficulty, topic, or search."""
    return CompanyLeetCodeService(db).get_company_questions(
        current_user.id,
        company_slug=company_slug,
        timeframe=timeframe,
        difficulty=difficulty,
        topic=topic,
        status=status,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/{company_slug}/problems/{problem_slug}/solve",
    response_model=DSAProblemResponse,
)
def solve_company_question(
    company_slug: str,
    problem_slug: str,
    payload: CompanyQuestionSolveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DSAProblemResponse:
    """Mark a company-tagged LeetCode problem solved/attempted in canonical DSA tracking."""
    return CompanyLeetCodeService(db).solve_company_question(
        current_user.id, company_slug, problem_slug, payload
    )
