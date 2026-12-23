"""Business logic services for the separate Job Tracker application."""

import uuid
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.base import utcnow
from app.models.job_tracker import (
    ApplicationStatusHistory,
    Company,
    CompanyPrepResource,
    InterviewSchedule,
    JobApplication,
)
from app.models.notification import Notification
from app.repositories.job_tracker_repository import (
    ApplicationStatusHistoryRepository,
    CompanyRepository,
    InterviewRepository,
    JobApplicationRepository,
    PrepResourceRepository,
)
from app.schemas.job_tracker import (
    CompanyCountItem,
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
    StatusCountItem,
    StatusHistoryResponse,
    TimelinePoint,
)
from app.services.time_utils import get_user_local_date

APPLICATION_STATUSES = [
    "Interested",
    "Applied",
    "Online Assessment",
    "Technical Interview",
    "Managerial Interview",
    "HR Interview",
    "Offer Received",
    "Rejected",
    "Withdrawn",
]
IN_PROGRESS_STATUSES = {
    "Applied",
    "Online Assessment",
    "Technical Interview",
    "Managerial Interview",
    "HR Interview",
}
INTERVIEW_STAGE_STATUSES = {
    "Online Assessment",
    "Technical Interview",
    "Managerial Interview",
    "HR Interview",
    "Offer Received",
}


class CompanyService:
    """Manages tracked target companies and careers portal links."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CompanyRepository(db)
        self.app_repo = JobApplicationRepository(db)
        self.res_repo = PrepResourceRepository(db)

    def get_or_create_company(
        self,
        user_id: uuid.UUID,
        name: str,
        careers_url: str = "",
        location: str = "",
    ) -> Company:
        clean_name = name.strip()
        existing = self.repo.get_by_name_ci(user_id, clean_name)
        if existing is not None:
            if careers_url.strip() and not existing.careers_url:
                existing.careers_url = careers_url.strip()
            if location.strip() and not existing.location:
                existing.location = location.strip()
            return existing
        company = Company(
            user_id=user_id,
            name=clean_name,
            careers_url=careers_url.strip(),
            location=location.strip(),
        )
        return self.repo.add(company)

    def list_companies(self, user_id: uuid.UUID) -> List[CompanyResponse]:
        companies = self.repo.list_by_user(user_id)
        apps = self.app_repo.list_by_user(user_id)
        resources = self.res_repo.list_by_user(user_id)

        app_counts: Counter[uuid.UUID] = Counter(a.company_id for a in apps)
        res_counts: Counter[uuid.UUID] = Counter(r.company_id for r in resources)

        return [
            CompanyResponse(
                id=c.id,
                name=c.name,
                careers_url=c.careers_url,
                website_url=c.website_url,
                industry=c.industry,
                location=c.location,
                notes=c.notes,
                applications_count=app_counts.get(c.id, 0),
                resources_count=res_counts.get(c.id, 0),
                created_at=c.created_at,
            )
            for c in companies
        ]

    def create_company(
        self, user_id: uuid.UUID, payload: CompanyCreateRequest
    ) -> CompanyResponse:
        existing = self.repo.get_by_name_ci(user_id, payload.name)
        if existing is not None:
            raise HTTPException(status_code=409, detail="Company already tracked.")
        company = self.repo.add(
            Company(
                user_id=user_id,
                name=payload.name.strip(),
                careers_url=payload.careers_url.strip(),
                website_url=payload.website_url.strip(),
                industry=payload.industry.strip(),
                location=payload.location.strip(),
                notes=payload.notes,
            )
        )
        self.db.commit()
        self.db.refresh(company)
        return CompanyResponse(
            id=company.id,
            name=company.name,
            careers_url=company.careers_url,
            website_url=company.website_url,
            industry=company.industry,
            location=company.location,
            notes=company.notes,
            applications_count=0,
            resources_count=0,
            created_at=company.created_at,
        )

    def update_company(
        self, user_id: uuid.UUID, company_id: uuid.UUID, payload: CompanyUpdateRequest
    ) -> CompanyResponse:
        company = self.repo.get_by_id(user_id, company_id)
        if company is None:
            raise HTTPException(status_code=404, detail="Company not found.")
        if payload.name is not None:
            clean = payload.name.strip()
            conflict = self.repo.get_by_name_ci(user_id, clean)
            if conflict is not None and conflict.id != company.id:
                raise HTTPException(status_code=409, detail="Another company has that name.")
            company.name = clean
            for app in self.app_repo.list_by_user(user_id, company_id=company.id):
                app.company_name = clean
        if payload.careers_url is not None:
            company.careers_url = payload.careers_url.strip()
        if payload.website_url is not None:
            company.website_url = payload.website_url.strip()
        if payload.industry is not None:
            company.industry = payload.industry.strip()
        if payload.location is not None:
            company.location = payload.location.strip()
        if payload.notes is not None:
            company.notes = payload.notes
        self.db.commit()
        self.db.refresh(company)
        all_companies = self.list_companies(user_id)
        return next(c for c in all_companies if c.id == company.id)

    def delete_company(self, user_id: uuid.UUID, company_id: uuid.UUID) -> None:
        company = self.repo.get_by_id(user_id, company_id)
        if company is None:
            raise HTTPException(status_code=404, detail="Company not found.")
        self.repo.delete(company)
        self.db.commit()


class JobApplicationService:
    """Manages job application CRUD and automatic status transition history."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = JobApplicationRepository(db)
        self.history_repo = ApplicationStatusHistoryRepository(db)
        self.company_svc = CompanyService(db)

    def list_applications(
        self,
        user_id: uuid.UUID,
        status: Optional[str] = None,
        company_id: Optional[uuid.UUID] = None,
        work_mode: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[JobApplicationSummaryResponse]:
        rows = self.repo.list_by_user(
            user_id,
            status=status,
            company_id=company_id,
            work_mode=work_mode,
            search=search,
        )
        return [self._to_summary(row) for row in rows]

    def get_application(
        self, user_id: uuid.UUID, application_id: uuid.UUID
    ) -> JobApplicationDetailResponse:
        app = self.repo.get_by_id(user_id, application_id)
        if app is None:
            raise HTTPException(status_code=404, detail="Job application not found.")
        return self._to_detail(app)

    def create_application(
        self, user_id: uuid.UUID, payload: JobApplicationCreateRequest
    ) -> JobApplicationDetailResponse:
        company = self.company_svc.get_or_create_company(
            user_id,
            payload.company_name,
            careers_url=payload.company_careers_url,
            location=payload.location,
        )
        applied_on = payload.date_applied or get_user_local_date(self.db, user_id)
        app = self.repo.add(
            JobApplication(
                user_id=user_id,
                company_id=company.id,
                company_name=company.name,
                job_title=payload.job_title.strip(),
                job_description=payload.job_description,
                job_posting_url=payload.job_posting_url.strip(),
                company_careers_url=(
                    payload.company_careers_url.strip() or company.careers_url
                ),
                location=payload.location.strip() or company.location,
                work_mode=payload.work_mode,
                salary_package=payload.salary_package.strip(),
                date_applied=applied_on,
                status=payload.status,
                personal_notes=payload.personal_notes,
            )
        )
        self.history_repo.add(
            ApplicationStatusHistory(
                application_id=app.id,
                user_id=user_id,
                from_status=None,
                to_status=payload.status,
                note="Application created",
                changed_at=utcnow(),
            )
        )
        self.db.commit()
        return self.get_application(user_id, app.id)

    def update_application(
        self,
        user_id: uuid.UUID,
        application_id: uuid.UUID,
        payload: JobApplicationUpdateRequest,
    ) -> JobApplicationDetailResponse:
        app = self.repo.get_by_id(user_id, application_id)
        if app is None:
            raise HTTPException(status_code=404, detail="Job application not found.")

        if payload.company_name is not None and payload.company_name.strip():
            company = self.company_svc.get_or_create_company(
                user_id,
                payload.company_name,
                careers_url=payload.company_careers_url or "",
                location=payload.location or "",
            )
            app.company_id = company.id
            app.company_name = company.name
        if payload.job_title is not None:
            app.job_title = payload.job_title.strip()
        if payload.job_description is not None:
            app.job_description = payload.job_description
        if payload.job_posting_url is not None:
            app.job_posting_url = payload.job_posting_url.strip()
        if payload.company_careers_url is not None:
            app.company_careers_url = payload.company_careers_url.strip()
        if payload.location is not None:
            app.location = payload.location.strip()
        if payload.work_mode is not None:
            app.work_mode = payload.work_mode
        if payload.salary_package is not None:
            app.salary_package = payload.salary_package.strip()
        if payload.date_applied is not None:
            app.date_applied = payload.date_applied
        if payload.personal_notes is not None:
            app.personal_notes = payload.personal_notes

        if payload.status is not None and payload.status != app.status:
            prev_status = app.status
            app.status = payload.status
            self.history_repo.add(
                ApplicationStatusHistory(
                    application_id=app.id,
                    user_id=user_id,
                    from_status=prev_status,
                    to_status=payload.status,
                    note="Status updated",
                    changed_at=utcnow(),
                )
            )

        self.db.commit()
        return self.get_application(user_id, app.id)

    def update_status(
        self,
        user_id: uuid.UUID,
        application_id: uuid.UUID,
        payload: JobApplicationStatusUpdateRequest,
    ) -> JobApplicationDetailResponse:
        app = self.repo.get_by_id(user_id, application_id)
        if app is None:
            raise HTTPException(status_code=404, detail="Job application not found.")
        prev = app.status
        app.status = payload.status
        self.history_repo.add(
            ApplicationStatusHistory(
                application_id=app.id,
                user_id=user_id,
                from_status=prev,
                to_status=payload.status,
                note=payload.note.strip() or f"Moved from {prev} to {payload.status}",
                changed_at=utcnow(),
            )
        )
        self.db.commit()
        return self.get_application(user_id, app.id)

    def get_history(
        self, user_id: uuid.UUID, application_id: uuid.UUID
    ) -> List[StatusHistoryResponse]:
        app = self.repo.get_by_id(user_id, application_id)
        if app is None:
            raise HTTPException(status_code=404, detail="Job application not found.")
        rows = self.history_repo.list_for_application(user_id, application_id)
        return [StatusHistoryResponse.model_validate(r) for r in rows]

    def delete_application(self, user_id: uuid.UUID, application_id: uuid.UUID) -> None:
        app = self.repo.get_by_id(user_id, application_id)
        if app is None:
            raise HTTPException(status_code=404, detail="Job application not found.")
        self.repo.delete(app)
        self.db.commit()

    def _to_summary(self, app: JobApplication) -> JobApplicationSummaryResponse:
        return JobApplicationSummaryResponse(
            id=app.id,
            company_id=app.company_id,
            company_name=app.company_name,
            job_title=app.job_title,
            job_description=app.job_description,
            job_posting_url=app.job_posting_url,
            company_careers_url=app.company_careers_url,
            location=app.location,
            work_mode=app.work_mode,
            salary_package=app.salary_package,
            date_applied=app.date_applied,
            status=app.status,
            personal_notes=app.personal_notes,
            interviews_count=len(app.interviews),
            resources_count=len(app.prep_resources),
            created_at=app.created_at,
            updated_at=app.updated_at,
        )

    def _to_detail(self, app: JobApplication) -> JobApplicationDetailResponse:
        summary = self._to_summary(app)
        return JobApplicationDetailResponse(
            **summary.model_dump(),
            status_history=[StatusHistoryResponse.model_validate(h) for h in app.status_history],
            interviews=[
                InterviewResponse(
                    id=iv.id,
                    application_id=iv.application_id,
                    company_id=iv.company_id,
                    company_name=app.company_name,
                    job_title=app.job_title,
                    interview_round=iv.interview_round,
                    scheduled_at=iv.scheduled_at,
                    duration_minutes=iv.duration_minutes,
                    meeting_link=iv.meeting_link,
                    preparation_notes=iv.preparation_notes,
                    reminder_enabled=iv.reminder_enabled,
                    reminder_minutes_before=iv.reminder_minutes_before,
                    feedback=iv.feedback,
                    outcome=iv.outcome,
                    created_at=iv.created_at,
                )
                for iv in app.interviews
            ],
            prep_resources=[
                PrepResourceResponse(
                    id=pr.id,
                    company_id=pr.company_id,
                    application_id=pr.application_id,
                    company_name=app.company_name,
                    job_title=app.job_title,
                    category=pr.category,
                    title=pr.title,
                    url=pr.url,
                    notes=pr.notes,
                    is_completed=pr.is_completed,
                    created_at=pr.created_at,
                )
                for pr in app.prep_resources
            ],
        )


class InterviewService:
    """Manages interview scheduling, feedback, outcomes, and reminders."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = InterviewRepository(db)
        self.app_repo = JobApplicationRepository(db)

    def list_interviews(
        self,
        user_id: uuid.UUID,
        application_id: Optional[uuid.UUID] = None,
        outcome: Optional[str] = None,
    ) -> List[InterviewResponse]:
        rows = self.repo.list_by_user(
            user_id, application_id=application_id, outcome=outcome
        )
        return [self._to_dto(iv) for iv in rows]

    def create_interview(
        self, user_id: uuid.UUID, payload: InterviewCreateRequest
    ) -> InterviewResponse:
        app = self.app_repo.get_by_id(user_id, payload.application_id)
        if app is None:
            raise HTTPException(status_code=404, detail="Job application not found.")

        iv = self.repo.add(
            InterviewSchedule(
                application_id=app.id,
                company_id=app.company_id,
                user_id=user_id,
                interview_round=payload.interview_round.strip(),
                scheduled_at=payload.scheduled_at,
                duration_minutes=payload.duration_minutes,
                meeting_link=payload.meeting_link.strip(),
                preparation_notes=payload.preparation_notes,
                reminder_enabled=payload.reminder_enabled,
                reminder_minutes_before=payload.reminder_minutes_before,
                feedback=payload.feedback,
                outcome=payload.outcome,
            )
        )
        if payload.reminder_enabled:
            self.db.add(
                Notification(
                    user_id=user_id,
                    category="interview",
                    title=f"Interview Scheduled: {app.company_name} ({iv.interview_round})",
                    message=(
                        f"{app.job_title} on {iv.scheduled_at.strftime('%Y-%m-%d %H:%M')}. "
                        f"Reminder set {iv.reminder_minutes_before}m before."
                    ),
                    action_url="/job-tracker/interviews",
                )
            )
        self.db.commit()
        loaded = self.repo.get_by_id(user_id, iv.id)
        return self._to_dto(loaded or iv)

    def update_interview(
        self,
        user_id: uuid.UUID,
        interview_id: uuid.UUID,
        payload: InterviewUpdateRequest,
    ) -> InterviewResponse:
        iv = self.repo.get_by_id(user_id, interview_id)
        if iv is None:
            raise HTTPException(status_code=404, detail="Interview not found.")

        if payload.interview_round is not None:
            iv.interview_round = payload.interview_round.strip()
        if payload.scheduled_at is not None:
            iv.scheduled_at = payload.scheduled_at
        if payload.duration_minutes is not None:
            iv.duration_minutes = payload.duration_minutes
        if payload.meeting_link is not None:
            iv.meeting_link = payload.meeting_link.strip()
        if payload.preparation_notes is not None:
            iv.preparation_notes = payload.preparation_notes
        if payload.reminder_enabled is not None:
            iv.reminder_enabled = payload.reminder_enabled
        if payload.reminder_minutes_before is not None:
            iv.reminder_minutes_before = payload.reminder_minutes_before
        if payload.feedback is not None:
            iv.feedback = payload.feedback
        if payload.outcome is not None:
            iv.outcome = payload.outcome

        self.db.commit()
        loaded = self.repo.get_by_id(user_id, iv.id)
        return self._to_dto(loaded or iv)

    def delete_interview(self, user_id: uuid.UUID, interview_id: uuid.UUID) -> None:
        iv = self.repo.get_by_id(user_id, interview_id)
        if iv is None:
            raise HTTPException(status_code=404, detail="Interview not found.")
        self.repo.delete(iv)
        self.db.commit()

    def _to_dto(self, iv: InterviewSchedule) -> InterviewResponse:
        return InterviewResponse(
            id=iv.id,
            application_id=iv.application_id,
            company_id=iv.company_id,
            company_name=iv.application.company_name if iv.application else "",
            job_title=iv.application.job_title if iv.application else "",
            interview_round=iv.interview_round,
            scheduled_at=iv.scheduled_at,
            duration_minutes=iv.duration_minutes,
            meeting_link=iv.meeting_link,
            preparation_notes=iv.preparation_notes,
            reminder_enabled=iv.reminder_enabled,
            reminder_minutes_before=iv.reminder_minutes_before,
            feedback=iv.feedback,
            outcome=iv.outcome,
            created_at=iv.created_at,
        )


class PrepResourceService:
    """Manages company- and application-specific interview preparation resources."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = PrepResourceRepository(db)
        self.company_repo = CompanyRepository(db)
        self.app_repo = JobApplicationRepository(db)

    def list_resources(
        self,
        user_id: uuid.UUID,
        company_id: Optional[uuid.UUID] = None,
        application_id: Optional[uuid.UUID] = None,
        category: Optional[str] = None,
    ) -> List[PrepResourceResponse]:
        rows = self.repo.list_by_user(
            user_id,
            company_id=company_id,
            application_id=application_id,
            category=category,
        )
        return [self._to_dto(r) for r in rows]

    def create_resource(
        self, user_id: uuid.UUID, payload: PrepResourceCreateRequest
    ) -> PrepResourceResponse:
        company = self.company_repo.get_by_id(user_id, payload.company_id)
        if company is None:
            raise HTTPException(status_code=404, detail="Company not found.")

        if payload.application_id is not None:
            app = self.app_repo.get_by_id(user_id, payload.application_id)
            if app is None:
                raise HTTPException(status_code=404, detail="Job application not found.")

        res = self.repo.add(
            CompanyPrepResource(
                company_id=payload.company_id,
                application_id=payload.application_id,
                user_id=user_id,
                category=payload.category,
                title=payload.title.strip(),
                url=payload.url.strip(),
                notes=payload.notes,
                is_completed=False,
            )
        )
        self.db.commit()
        loaded = self.repo.get_by_id(user_id, res.id)
        return self._to_dto(loaded or res)

    def update_resource(
        self,
        user_id: uuid.UUID,
        resource_id: uuid.UUID,
        payload: PrepResourceUpdateRequest,
    ) -> PrepResourceResponse:
        res = self.repo.get_by_id(user_id, resource_id)
        if res is None:
            raise HTTPException(status_code=404, detail="Preparation resource not found.")
        if payload.category is not None:
            res.category = payload.category
        if payload.title is not None:
            res.title = payload.title.strip()
        if payload.url is not None:
            res.url = payload.url.strip()
        if payload.notes is not None:
            res.notes = payload.notes
        if payload.is_completed is not None:
            res.is_completed = payload.is_completed
        self.db.commit()
        loaded = self.repo.get_by_id(user_id, res.id)
        return self._to_dto(loaded or res)

    def delete_resource(self, user_id: uuid.UUID, resource_id: uuid.UUID) -> None:
        res = self.repo.get_by_id(user_id, resource_id)
        if res is None:
            raise HTTPException(status_code=404, detail="Preparation resource not found.")
        self.repo.delete(res)
        self.db.commit()

    def _to_dto(self, r: CompanyPrepResource) -> PrepResourceResponse:
        return PrepResourceResponse(
            id=r.id,
            company_id=r.company_id,
            application_id=r.application_id,
            company_name=r.company.name if r.company else "",
            job_title=r.application.job_title if r.application else "",
            category=r.category,
            title=r.title,
            url=r.url,
            notes=r.notes,
            is_completed=r.is_completed,
            created_at=r.created_at,
        )


class JobAnalyticsService:
    """Computes live Job Tracker dashboard metrics and search analytics from DB records."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.app_repo = JobApplicationRepository(db)
        self.iv_repo = InterviewRepository(db)
        self.app_svc = JobApplicationService(db)
        self.iv_svc = InterviewService(db)

    def _upcoming_interviews(
        self, user_id: uuid.UUID, all_interviews: List[InterviewSchedule]
    ) -> List[InterviewResponse]:
        now_utc = datetime.now(timezone.utc)
        upcoming: List[InterviewResponse] = []
        for iv in all_interviews:
            dt = iv.scheduled_at
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if iv.outcome == "Scheduled" and dt >= now_utc:
                upcoming.append(self.iv_svc._to_dto(iv))
        return upcoming

    def get_dashboard(self, user_id: uuid.UUID) -> JobDashboardResponse:
        apps = self.app_repo.list_by_user(user_id)
        interviews = self.iv_repo.list_by_user(user_id)
        upcoming = self._upcoming_interviews(user_id, interviews)

        return JobDashboardResponse(
            total_applications=len(apps),
            applications_in_progress=sum(1 for a in apps if a.status in IN_PROGRESS_STATUSES),
            interviews_scheduled=len(upcoming),
            offers_received=sum(1 for a in apps if a.status == "Offer Received"),
            rejected_applications=sum(1 for a in apps if a.status == "Rejected"),
            upcoming_interviews=upcoming[:6],
            recent_applications=[self.app_svc._to_summary(a) for a in apps[:8]],
        )

    def get_analytics(self, user_id: uuid.UUID) -> JobAnalyticsResponse:
        apps = self.app_repo.list_by_user(user_id)
        interviews = self.iv_repo.list_by_user(user_id)
        upcoming = self._upcoming_interviews(user_id, interviews)

        status_counts: Counter[str] = Counter(a.status for a in apps)
        company_counts: Counter[str] = Counter(a.company_name for a in apps)
        timeline_counts: Dict[str, int] = defaultdict(int)
        for a in apps:
            wk = a.date_applied.strftime("%Y-%m-%d")
            timeline_counts[wk] += 1

        # Interview conversion: submitted applications (non-Interested) that reached interview stage or have interviews
        submitted = [a for a in apps if a.status != "Interested"]
        app_ids_with_iv = {iv.application_id for iv in interviews}
        converted = sum(
            1
            for a in submitted
            if a.status in INTERVIEW_STAGE_STATUSES or a.id in app_ids_with_iv
        )
        conversion_rate = (
            round((converted / len(submitted)) * 100, 1) if submitted else 0.0
        )

        return JobAnalyticsResponse(
            total_applications=len(apps),
            applications_in_progress=sum(1 for a in apps if a.status in IN_PROGRESS_STATUSES),
            interviews_scheduled=len(upcoming),
            interview_conversion_rate=conversion_rate,
            offers_received=status_counts.get("Offer Received", 0),
            rejected_applications=status_counts.get("Rejected", 0),
            withdrawn_applications=status_counts.get("Withdrawn", 0),
            applications_over_time=[
                TimelinePoint(period=k, count=timeline_counts[k])
                for k in sorted(timeline_counts.keys())
            ],
            applications_by_status=[
                StatusCountItem(status=st, count=status_counts.get(st, 0))
                for st in APPLICATION_STATUSES
            ],
            company_distribution=[
                CompanyCountItem(company_name=name, count=cnt)
                for name, cnt in company_counts.most_common(10)
            ],
            upcoming_interviews=upcoming,
        )
