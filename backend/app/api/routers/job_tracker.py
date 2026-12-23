"""API router for the standalone Job Tracker application module (/api/job-tracker/*)."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.job_tracker import (
    CompanyCreateRequest,
    CompanyResponse,
    CompanyUpdateRequest,
    InterviewCreateRequest,
    InterviewResponse,
    InterviewUpdateRequest,
    JobAnalyticsResponse,
    JobApplicationCreateRequest,
    JobApplicationDetailResponse,
    JobApplicationStatusUpdateRequest,
    JobApplicationSummaryResponse,
    JobApplicationUpdateRequest,
    JobDashboardResponse,
    PrepResourceCreateRequest,
    PrepResourceResponse,
    PrepResourceUpdateRequest,
    StatusHistoryResponse,
)
from app.services.job_tracker_service import (
    CompanyService,
    InterviewService,
    JobAnalyticsService,
    JobApplicationService,
    PrepResourceService,
)

router = APIRouter(prefix="/api/job-tracker", tags=["Job Tracker"])


# ---- Dashboard & Analytics ----


@router.get("/dashboard", response_model=JobDashboardResponse)
def get_job_tracker_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobDashboardResponse:
    """Return Job Tracker dashboard KPIs, upcoming interviews, and recent applications."""
    return JobAnalyticsService(db).get_dashboard(current_user.id)


@router.get("/analytics", response_model=JobAnalyticsResponse)
def get_job_tracker_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobAnalyticsResponse:
    """Return job search conversion rate, timeline, status breakdown, and company distribution."""
    return JobAnalyticsService(db).get_analytics(current_user.id)


# ---- Companies ----


@router.get("/companies", response_model=List[CompanyResponse])
def list_companies(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[CompanyResponse]:
    return CompanyService(db).list_companies(current_user.id)


@router.post("/companies", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompanyResponse:
    return CompanyService(db).create_company(current_user.id, payload)


@router.patch("/companies/{company_id}", response_model=CompanyResponse)
def update_company(
    company_id: uuid.UUID,
    payload: CompanyUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompanyResponse:
    return CompanyService(db).update_company(current_user.id, company_id, payload)


@router.delete("/companies/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company(
    company_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    CompanyService(db).delete_company(current_user.id, company_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Job Applications & Status History ----


@router.get("/applications", response_model=List[JobApplicationSummaryResponse])
def list_applications(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    company_id: Optional[uuid.UUID] = Query(default=None),
    work_mode: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[JobApplicationSummaryResponse]:
    return JobApplicationService(db).list_applications(
        current_user.id,
        status=status_filter,
        company_id=company_id,
        work_mode=work_mode,
        search=search,
    )


@router.post(
    "/applications",
    response_model=JobApplicationDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    payload: JobApplicationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobApplicationDetailResponse:
    return JobApplicationService(db).create_application(current_user.id, payload)


@router.get("/applications/{application_id}", response_model=JobApplicationDetailResponse)
def get_application_detail(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobApplicationDetailResponse:
    return JobApplicationService(db).get_application(current_user.id, application_id)


@router.patch("/applications/{application_id}", response_model=JobApplicationDetailResponse)
def update_application(
    application_id: uuid.UUID,
    payload: JobApplicationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobApplicationDetailResponse:
    return JobApplicationService(db).update_application(
        current_user.id, application_id, payload
    )


@router.patch("/applications/{application_id}/status", response_model=JobApplicationDetailResponse)
def update_application_status(
    application_id: uuid.UUID,
    payload: JobApplicationStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobApplicationDetailResponse:
    return JobApplicationService(db).update_status(current_user.id, application_id, payload)


@router.get("/applications/{application_id}/history", response_model=List[StatusHistoryResponse])
def get_application_history(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[StatusHistoryResponse]:
    return JobApplicationService(db).get_history(current_user.id, application_id)


@router.delete("/applications/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    JobApplicationService(db).delete_application(current_user.id, application_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Interview Management ----


@router.get("/interviews", response_model=List[InterviewResponse])
def list_interviews(
    application_id: Optional[uuid.UUID] = Query(default=None),
    outcome: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[InterviewResponse]:
    return InterviewService(db).list_interviews(
        current_user.id, application_id=application_id, outcome=outcome
    )


@router.post("/interviews", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
def schedule_interview(
    payload: InterviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).create_interview(current_user.id, payload)


@router.patch("/interviews/{interview_id}", response_model=InterviewResponse)
def update_interview(
    interview_id: uuid.UUID,
    payload: InterviewUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).update_interview(current_user.id, interview_id, payload)


@router.delete("/interviews/{interview_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_interview(
    interview_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    InterviewService(db).delete_interview(current_user.id, interview_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Company-Specific Preparation Resources ----


@router.get("/resources", response_model=List[PrepResourceResponse])
def list_prep_resources(
    company_id: Optional[uuid.UUID] = Query(default=None),
    application_id: Optional[uuid.UUID] = Query(default=None),
    category: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[PrepResourceResponse]:
    return PrepResourceService(db).list_resources(
        current_user.id,
        company_id=company_id,
        application_id=application_id,
        category=category,
    )


@router.post("/resources", response_model=PrepResourceResponse, status_code=status.HTTP_201_CREATED)
def create_prep_resource(
    payload: PrepResourceCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PrepResourceResponse:
    return PrepResourceService(db).create_resource(current_user.id, payload)


@router.patch("/resources/{resource_id}", response_model=PrepResourceResponse)
def update_prep_resource(
    resource_id: uuid.UUID,
    payload: PrepResourceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PrepResourceResponse:
    return PrepResourceService(db).update_resource(current_user.id, resource_id, payload)


@router.delete("/resources/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prep_resource(
    resource_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    PrepResourceService(db).delete_resource(current_user.id, resource_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
