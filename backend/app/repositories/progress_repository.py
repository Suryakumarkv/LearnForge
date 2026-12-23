"""Data access repository for Revision Schedules, Analytics snapshots, 6M Backend milestones/skills, and GitHub activity."""

import uuid
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.backend_roadmap import (
    BackendMilestone,
    BackendPlanConfig,
    BackendSkillProgress,
)
from app.models.dsa import DSAAttempt, DSAProblem
from app.models.github import GitHubAccount, GitHubCommit, GitHubEvent, GitHubRepository
from app.models.planner import DailyTask, StudySession
from app.models.project import Project
from app.models.revision import RevisionSchedule
from app.models.roadmap import Roadmap, RoadmapPhase, Topic


class ProgressRepository:
    """Encapsulates persistence for revision schedules, 6-month progress, GitHub logs, and analytics reads."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # ---- Revisions ----

    def list_revisions(
        self, user_id: uuid.UUID, item_type: Optional[str] = None
    ) -> List[RevisionSchedule]:
        stmt = select(RevisionSchedule).where(RevisionSchedule.user_id == user_id)
        if item_type is not None:
            stmt = stmt.where(RevisionSchedule.item_type == item_type)
        return list(self.db.scalars(stmt.order_by(RevisionSchedule.due_date.asc())))

    def get_revision_by_id(
        self, user_id: uuid.UUID, revision_id: uuid.UUID
    ) -> Optional[RevisionSchedule]:
        return self.db.scalar(
            select(RevisionSchedule).where(
                RevisionSchedule.id == revision_id, RevisionSchedule.user_id == user_id
            )
        )

    def get_revision_for_topic(
        self, user_id: uuid.UUID, topic_id: uuid.UUID
    ) -> Optional[RevisionSchedule]:
        return self.db.scalar(
            select(RevisionSchedule).where(
                RevisionSchedule.user_id == user_id,
                RevisionSchedule.topic_id == topic_id,
            )
        )

    def get_revision_for_problem(
        self, user_id: uuid.UUID, problem_id: uuid.UUID
    ) -> Optional[RevisionSchedule]:
        return self.db.scalar(
            select(RevisionSchedule).where(
                RevisionSchedule.user_id == user_id,
                RevisionSchedule.dsa_problem_id == problem_id,
            )
        )

    def get_next_due_revision(
        self, user_id: uuid.UUID, due_on_or_before: date
    ) -> Optional[RevisionSchedule]:
        return self.db.scalar(
            select(RevisionSchedule)
            .where(
                RevisionSchedule.user_id == user_id,
                RevisionSchedule.status != "Mastered",
                RevisionSchedule.due_date <= due_on_or_before,
            )
            .order_by(RevisionSchedule.due_date.asc())
            .limit(1)
        )

    def list_due_revisions(
        self, user_id: uuid.UUID, due_on_or_before: date
    ) -> List[RevisionSchedule]:
        return list(
            self.db.scalars(
                select(RevisionSchedule).where(
                    RevisionSchedule.user_id == user_id,
                    RevisionSchedule.status != "Mastered",
                    RevisionSchedule.due_date <= due_on_or_before,
                )
            )
        )

    def add_revision(self, revision: RevisionSchedule) -> RevisionSchedule:
        self.db.add(revision)
        return revision

    # ---- Analytics Read Models ----

    def list_domain_topics(self, user_id: uuid.UUID, domain_slug: str) -> List[Topic]:
        return list(
            self.db.scalars(
                select(Topic)
                .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
                .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
                .where(Roadmap.user_id == user_id, Roadmap.domain_slug == domain_slug)
            )
        )

    def list_phases_with_topics(
        self, user_id: uuid.UUID, domain_slug: str
    ) -> List[RoadmapPhase]:
        roadmap = self.db.scalar(
            select(Roadmap).where(
                Roadmap.user_id == user_id,
                Roadmap.domain_slug == domain_slug,
            )
        )
        if roadmap is None:
            return []
        return list(
            self.db.scalars(
                select(RoadmapPhase)
                .where(RoadmapPhase.roadmap_id == roadmap.id)
                .options(selectinload(RoadmapPhase.topics))
                .order_by(RoadmapPhase.phase_number.asc())
            )
        )

    def list_dsa_problems(self, user_id: uuid.UUID) -> List[DSAProblem]:
        return list(self.db.scalars(select(DSAProblem).where(DSAProblem.user_id == user_id)))

    def list_projects(self, user_id: uuid.UUID) -> List[Project]:
        return list(self.db.scalars(select(Project).where(Project.user_id == user_id)))

    def list_completed_study_sessions(
        self, user_id: uuid.UUID, since: Optional[datetime] = None
    ) -> List[StudySession]:
        stmt = select(StudySession).where(
            StudySession.user_id == user_id,
            StudySession.is_active == False,  # noqa: E712
        )
        if since is not None:
            stmt = stmt.where(StudySession.started_at >= since)
        return list(self.db.scalars(stmt))

    def list_dsa_attempts(
        self, user_id: uuid.UUID, since: Optional[datetime] = None
    ) -> List[DSAAttempt]:
        stmt = select(DSAAttempt).where(DSAAttempt.user_id == user_id)
        if since is not None:
            stmt = stmt.where(DSAAttempt.created_at >= since)
        return list(self.db.scalars(stmt))

    def list_completed_daily_tasks(self, user_id: uuid.UUID) -> List[DailyTask]:
        return list(
            self.db.scalars(
                select(DailyTask).where(
                    DailyTask.user_id == user_id,
                    DailyTask.is_completed == True,  # noqa: E712
                )
            )
        )

    # ---- 6-Month Backend Plan Config, Milestones, Skills ----

    def get_backend_plan_config(self, user_id: uuid.UUID) -> Optional[BackendPlanConfig]:
        return self.db.scalar(
            select(BackendPlanConfig).where(BackendPlanConfig.user_id == user_id)
        )

    def add_backend_plan_config(self, config: BackendPlanConfig) -> BackendPlanConfig:
        self.db.add(config)
        return config

    def list_backend_milestone_indices(self, user_id: uuid.UUID) -> List[int]:
        return list(
            self.db.scalars(
                select(BackendMilestone.order_index).where(
                    BackendMilestone.user_id == user_id
                )
            )
        )

    def list_backend_milestones(self, user_id: uuid.UUID) -> List[BackendMilestone]:
        return list(
            self.db.scalars(
                select(BackendMilestone)
                .where(BackendMilestone.user_id == user_id)
                .order_by(BackendMilestone.order_index.asc())
            )
        )

    def get_backend_milestone(
        self, user_id: uuid.UUID, milestone_id: uuid.UUID
    ) -> Optional[BackendMilestone]:
        return self.db.scalar(
            select(BackendMilestone).where(
                BackendMilestone.id == milestone_id,
                BackendMilestone.user_id == user_id,
            )
        )

    def add_backend_milestone(self, ms: BackendMilestone) -> BackendMilestone:
        self.db.add(ms)
        return ms

    def list_backend_skill_keys(self, user_id: uuid.UUID) -> List[str]:
        return list(
            self.db.scalars(
                select(BackendSkillProgress.item_key).where(
                    BackendSkillProgress.user_id == user_id
                )
            )
        )

    def list_backend_skills(self, user_id: uuid.UUID) -> List[BackendSkillProgress]:
        return list(
            self.db.scalars(
                select(BackendSkillProgress)
                .where(BackendSkillProgress.user_id == user_id)
                .order_by(BackendSkillProgress.item_key.asc())
            )
        )

    def get_backend_skill(
        self, user_id: uuid.UUID, skill_id: uuid.UUID
    ) -> Optional[BackendSkillProgress]:
        return self.db.scalar(
            select(BackendSkillProgress).where(
                BackendSkillProgress.id == skill_id,
                BackendSkillProgress.user_id == user_id,
            )
        )

    def add_backend_skill(self, skill: BackendSkillProgress) -> BackendSkillProgress:
        self.db.add(skill)
        return skill

    # ---- GitHub Integration Persistence ----

    def get_github_account(self, user_id: uuid.UUID) -> Optional[GitHubAccount]:
        return self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.user_id == user_id)
        )

    def get_github_account_by_username(self, username: str) -> Optional[GitHubAccount]:
        return self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.username == username)
        )

    def list_github_repositories(
        self,
        user_id: uuid.UUID,
        account_id: Optional[uuid.UUID] = None,
        tracked_only: bool = False,
    ) -> List[GitHubRepository]:
        stmt = select(GitHubRepository).where(GitHubRepository.user_id == user_id)
        if account_id is not None:
            stmt = stmt.where(GitHubRepository.account_id == account_id)
        if tracked_only:
            stmt = stmt.where(GitHubRepository.is_tracked == True)  # noqa: E712
        return list(
            self.db.scalars(
                stmt.order_by(
                    GitHubRepository.is_tracked.desc(),
                    GitHubRepository.last_pushed_at.desc(),
                )
            )
        )

    def get_github_repository(
        self, user_id: uuid.UUID, repo_id: uuid.UUID
    ) -> Optional[GitHubRepository]:
        return self.db.scalar(
            select(GitHubRepository).where(
                GitHubRepository.id == repo_id, GitHubRepository.user_id == user_id
            )
        )

    def list_github_events(
        self, user_id: uuid.UUID, since: Optional[datetime] = None
    ) -> List[GitHubEvent]:
        stmt = select(GitHubEvent).where(GitHubEvent.user_id == user_id)
        if since is not None:
            stmt = stmt.where(GitHubEvent.occurred_at >= since)
        return list(self.db.scalars(stmt.order_by(GitHubEvent.occurred_at.desc())))

    def list_github_commits(
        self, user_id: uuid.UUID, since: Optional[datetime] = None
    ) -> List[GitHubCommit]:
        stmt = select(GitHubCommit).where(GitHubCommit.user_id == user_id)
        if since is not None:
            stmt = stmt.where(GitHubCommit.committed_at >= since)
        return list(self.db.scalars(stmt.order_by(GitHubCommit.committed_at.desc())))

    def get_github_commit(
        self, user_id: uuid.UUID, commit_id: uuid.UUID
    ) -> Optional[GitHubCommit]:
        return self.db.scalar(
            select(GitHubCommit).where(
                GitHubCommit.id == commit_id, GitHubCommit.user_id == user_id
            )
        )

    def find_github_event_id(self, user_id: uuid.UUID, external_event_id: str) -> Optional[uuid.UUID]:
        return self.db.scalar(
            select(GitHubEvent.id).where(
                GitHubEvent.user_id == user_id,
                GitHubEvent.external_event_id == external_event_id,
            )
        )

    def find_github_commit_id(self, user_id: uuid.UUID, sha: str) -> Optional[uuid.UUID]:
        return self.db.scalar(
            select(GitHubCommit.id).where(
                GitHubCommit.user_id == user_id, GitHubCommit.sha == sha
            )
        )

    def add_entity(self, obj: object) -> None:
        self.db.add(obj)

    def delete_entity(self, obj: object) -> None:
        self.db.delete(obj)
