"""Data access repository for Projects, Project Milestones, and Project Tasks."""

import uuid
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.project import Project, ProjectMilestone, ProjectTask


class ProjectRepository:
    """Encapsulates SQLAlchemy persistence for portfolio projects and Kanban boards."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_project_titles(self, user_id: uuid.UUID) -> List[str]:
        return list(
            self.db.scalars(select(Project.title).where(Project.user_id == user_id))
        )

    def list_projects(
        self, user_id: uuid.UUID, domain_slug: Optional[str] = None
    ) -> List[Project]:
        stmt = (
            select(Project)
            .where(Project.user_id == user_id)
            .options(selectinload(Project.milestones), selectinload(Project.tasks))
            .order_by(Project.order_index.asc())
        )
        if domain_slug:
            stmt = stmt.where(Project.domain_slug == domain_slug)
        return list(self.db.scalars(stmt.execution_options(populate_existing=True)))

    def get_project_by_id(
        self, user_id: uuid.UUID, project_id: uuid.UUID
    ) -> Optional[Project]:
        return self.db.scalar(
            select(Project)
            .where(Project.id == project_id, Project.user_id == user_id)
            .options(selectinload(Project.milestones), selectinload(Project.tasks))
            .execution_options(populate_existing=True)
        )

    def get_active_project_task(
        self, user_id: uuid.UUID, domain_slug: Optional[str] = None
    ) -> Optional[ProjectTask]:
        stmt = (
            select(ProjectTask)
            .join(Project, ProjectTask.project_id == Project.id)
            .where(Project.user_id == user_id, ProjectTask.status != "Completed")
        )
        if domain_slug:
            stmt = stmt.where(Project.domain_slug == domain_slug)
        return self.db.scalar(
            stmt.order_by(Project.order_index.asc(), ProjectTask.order_index.asc()).limit(1)
        )

    def get_next_incomplete_project_task(
        self, user_id: uuid.UUID, domain_slug: str
    ) -> Optional[tuple[Project, Optional[ProjectTask]]]:
        proj = self.db.scalar(
            select(Project)
            .where(
                Project.user_id == user_id,
                Project.domain_slug == domain_slug,
                Project.status != "Completed",
            )
            .order_by(Project.order_index.asc())
            .limit(1)
        )
        if proj is None:
            return None
        task = self.db.scalar(
            select(ProjectTask)
            .where(ProjectTask.project_id == proj.id, ProjectTask.status != "Completed")
            .order_by(ProjectTask.order_index.asc())
            .limit(1)
        )
        return proj, task

    def get_task_by_id(
        self, user_id: uuid.UUID, task_id: uuid.UUID
    ) -> Optional[ProjectTask]:
        return self.db.scalar(
            select(ProjectTask)
            .join(Project, ProjectTask.project_id == Project.id)
            .where(ProjectTask.id == task_id, Project.user_id == user_id)
        )

    def get_milestone_by_id(
        self, user_id: uuid.UUID, milestone_id: uuid.UUID
    ) -> Optional[ProjectMilestone]:
        return self.db.scalar(
            select(ProjectMilestone)
            .join(Project, ProjectMilestone.project_id == Project.id)
            .where(ProjectMilestone.id == milestone_id, Project.user_id == user_id)
        )

    def add_project(self, project: Project) -> Project:
        self.db.add(project)
        self.db.flush()
        return project

    def add_task(self, task: ProjectTask) -> ProjectTask:
        self.db.add(task)
        return task

    def add_milestone(self, milestone: ProjectMilestone) -> ProjectMilestone:
        self.db.add(milestone)
        return milestone
