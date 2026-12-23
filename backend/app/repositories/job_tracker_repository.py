"""Data-access repositories for the Job Tracker domain (strictly separated from business services)."""

import uuid
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.job_tracker import (
    ApplicationStatusHistory,
    Company,
    CompanyPrepResource,
    InterviewSchedule,
    JobApplication,
)


class CompanyRepository:
    """Persistence operations for tracked companies."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(self, user_id: uuid.UUID) -> List[Company]:
        return list(
            self.db.scalars(
                select(Company)
                .where(Company.user_id == user_id)
                .order_by(Company.name.asc())
            )
        )

    def get_by_id(self, user_id: uuid.UUID, company_id: uuid.UUID) -> Optional[Company]:
        return self.db.scalar(
            select(Company).where(Company.id == company_id, Company.user_id == user_id)
        )

    def get_by_name_ci(self, user_id: uuid.UUID, name: str) -> Optional[Company]:
        normalized = name.strip().lower()
        return self.db.scalar(
            select(Company).where(
                Company.user_id == user_id,
                func.lower(Company.name) == normalized,
            )
        )

    def add(self, company: Company) -> Company:
        self.db.add(company)
        self.db.flush()
        return company

    def delete(self, company: Company) -> None:
        self.db.delete(company)


class JobApplicationRepository:
    """Persistence operations for job applications."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(
        self,
        user_id: uuid.UUID,
        status: Optional[str] = None,
        company_id: Optional[uuid.UUID] = None,
        work_mode: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[JobApplication]:
        stmt = (
            select(JobApplication)
            .where(JobApplication.user_id == user_id)
            .options(
                selectinload(JobApplication.status_history),
                selectinload(JobApplication.interviews),
                selectinload(JobApplication.prep_resources),
            )
            .order_by(JobApplication.date_applied.desc(), JobApplication.created_at.desc())
        )
        if status:
            stmt = stmt.where(JobApplication.status == status)
        if company_id:
            stmt = stmt.where(JobApplication.company_id == company_id)
        if work_mode:
            stmt = stmt.where(JobApplication.work_mode == work_mode)
        if search:
            like = f"%{search.strip()}%"
            stmt = stmt.where(
                JobApplication.company_name.ilike(like)
                | JobApplication.job_title.ilike(like)
                | JobApplication.location.ilike(like)
            )
        return list(self.db.scalars(stmt.execution_options(populate_existing=True)))

    def get_by_id(
        self, user_id: uuid.UUID, application_id: uuid.UUID
    ) -> Optional[JobApplication]:
        return self.db.scalar(
            select(JobApplication)
            .where(
                JobApplication.id == application_id,
                JobApplication.user_id == user_id,
            )
            .options(
                selectinload(JobApplication.status_history),
                selectinload(JobApplication.interviews),
                selectinload(JobApplication.prep_resources),
            )
            .execution_options(populate_existing=True)
        )

    def add(self, application: JobApplication) -> JobApplication:
        self.db.add(application)
        self.db.flush()
        return application

    def delete(self, application: JobApplication) -> None:
        self.db.delete(application)


class ApplicationStatusHistoryRepository:
    """Persistence operations for application status transitions."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_application(
        self, user_id: uuid.UUID, application_id: uuid.UUID
    ) -> List[ApplicationStatusHistory]:
        return list(
            self.db.scalars(
                select(ApplicationStatusHistory)
                .where(
                    ApplicationStatusHistory.user_id == user_id,
                    ApplicationStatusHistory.application_id == application_id,
                )
                .order_by(ApplicationStatusHistory.changed_at.desc())
            )
        )

    def add(self, entry: ApplicationStatusHistory) -> ApplicationStatusHistory:
        self.db.add(entry)
        self.db.flush()
        return entry


class InterviewRepository:
    """Persistence operations for scheduled interviews."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(
        self,
        user_id: uuid.UUID,
        application_id: Optional[uuid.UUID] = None,
        outcome: Optional[str] = None,
    ) -> List[InterviewSchedule]:
        stmt = (
            select(InterviewSchedule)
            .where(InterviewSchedule.user_id == user_id)
            .options(selectinload(InterviewSchedule.application))
            .order_by(InterviewSchedule.scheduled_at.asc())
        )
        if application_id:
            stmt = stmt.where(InterviewSchedule.application_id == application_id)
        if outcome:
            stmt = stmt.where(InterviewSchedule.outcome == outcome)
        return list(self.db.scalars(stmt.execution_options(populate_existing=True)))

    def get_by_id(
        self, user_id: uuid.UUID, interview_id: uuid.UUID
    ) -> Optional[InterviewSchedule]:
        return self.db.scalar(
            select(InterviewSchedule)
            .where(
                InterviewSchedule.id == interview_id,
                InterviewSchedule.user_id == user_id,
            )
            .options(selectinload(InterviewSchedule.application))
            .execution_options(populate_existing=True)
        )

    def add(self, interview: InterviewSchedule) -> InterviewSchedule:
        self.db.add(interview)
        self.db.flush()
        return interview

    def delete(self, interview: InterviewSchedule) -> None:
        self.db.delete(interview)


class PrepResourceRepository:
    """Persistence operations for company-specific preparation resources."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(
        self,
        user_id: uuid.UUID,
        company_id: Optional[uuid.UUID] = None,
        application_id: Optional[uuid.UUID] = None,
        category: Optional[str] = None,
    ) -> List[CompanyPrepResource]:
        stmt = (
            select(CompanyPrepResource)
            .where(CompanyPrepResource.user_id == user_id)
            .options(
                selectinload(CompanyPrepResource.company),
                selectinload(CompanyPrepResource.application),
            )
            .order_by(CompanyPrepResource.created_at.desc())
        )
        if company_id:
            stmt = stmt.where(CompanyPrepResource.company_id == company_id)
        if application_id:
            stmt = stmt.where(CompanyPrepResource.application_id == application_id)
        if category:
            stmt = stmt.where(CompanyPrepResource.category == category)
        return list(self.db.scalars(stmt.execution_options(populate_existing=True)))

    def get_by_id(
        self, user_id: uuid.UUID, resource_id: uuid.UUID
    ) -> Optional[CompanyPrepResource]:
        return self.db.scalar(
            select(CompanyPrepResource)
            .where(
                CompanyPrepResource.id == resource_id,
                CompanyPrepResource.user_id == user_id,
            )
            .options(
                selectinload(CompanyPrepResource.company),
                selectinload(CompanyPrepResource.application),
            )
            .execution_options(populate_existing=True)
        )

    def add(self, resource: CompanyPrepResource) -> CompanyPrepResource:
        self.db.add(resource)
        self.db.flush()
        return resource

    def delete(self, resource: CompanyPrepResource) -> None:
        self.db.delete(resource)
