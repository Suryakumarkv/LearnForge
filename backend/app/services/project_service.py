"""Project tracker service with seeding, Kanban workflow, milestones, and tasks."""

import uuid
from typing import List

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.project import Project, ProjectMilestone, ProjectTask
from app.models.roadmap import Roadmap, RoadmapPhase
from app.schemas.projects_analytics import (
    ProjectCreateRequest,
    ProjectMilestoneCreateRequest,
    ProjectMilestoneUpdateRequest,
    ProjectResponse,
    ProjectTaskCreateRequest,
    ProjectTaskUpdateRequest,
    ProjectUpdateRequest,
)
from app.seeds.projects_data import SEED_PROJECTS


class ProjectService:
    """Manages practical portfolio projects, Kanban tasks, and milestones."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def seed_projects(self, user_id: uuid.UUID) -> None:
        existing_titles = set(
            self.db.scalars(select(Project.title).where(Project.user_id == user_id))
        )

        roadmaps = list(
            self.db.scalars(select(Roadmap).where(Roadmap.user_id == user_id))
        )
        roadmap_by_slug = {r.domain_slug: r for r in roadmaps}
        phases_by_domain_num: dict[tuple[str, int], uuid.UUID] = {}
        for slug, rm in roadmap_by_slug.items():
            for ph in self.db.scalars(
                select(RoadmapPhase).where(RoadmapPhase.roadmap_id == rm.id)
            ):
                phases_by_domain_num[(slug, ph.phase_number)] = ph.id

        for idx, pdef in enumerate(SEED_PROJECTS):
            if pdef["title"] in existing_titles:
                continue
            domain_slug = pdef.get("domain_slug", "ai-engineering")
            project = Project(
                user_id=user_id,
                domain_slug=domain_slug,
                phase_id=phases_by_domain_num.get((domain_slug, pdef["phase_number"])),
                title=pdef["title"],
                description=pdef["description"],
                tech_stack=pdef["tech_stack"],
                status=pdef["status"],
                order_index=idx,
            )
            self.db.add(project)
            self.db.flush()

            for m_idx, m_title in enumerate(pdef["milestones"]):
                self.db.add(
                    ProjectMilestone(
                        project_id=project.id,
                        title=m_title,
                        is_completed=False,
                        order_index=m_idx,
                    )
                )
            for t_idx, (t_title, t_status) in enumerate(pdef["tasks"]):
                self.db.add(
                    ProjectTask(
                        project_id=project.id,
                        title=t_title,
                        status=t_status,
                        priority="Medium",
                        order_index=t_idx,
                    )
                )
        self.db.commit()

    def list_projects(
        self, user_id: uuid.UUID, domain_slug: str | None = None
    ) -> List[ProjectResponse]:
        self.seed_projects(user_id)
        stmt = (
            select(Project)
            .where(Project.user_id == user_id)
            .options(selectinload(Project.milestones), selectinload(Project.tasks))
            .order_by(Project.order_index.asc())
        )
        if domain_slug:
            stmt = stmt.where(Project.domain_slug == domain_slug)
        rows = list(self.db.scalars(stmt))
        return [self._to_response(p) for p in rows]

    def create_project(
        self, user_id: uuid.UUID, payload: ProjectCreateRequest
    ) -> ProjectResponse:
        count = len(self.list_projects(user_id))
        project = Project(
            user_id=user_id,
            domain_slug=payload.domain_slug,
            phase_id=payload.phase_id,
            title=payload.title.strip(),
            description=payload.description.strip(),
            tech_stack=payload.tech_stack,
            github_repo_url=payload.github_repo_url.strip(),
            demo_url=payload.demo_url.strip(),
            status=payload.status,
            order_index=count,
        )
        self.db.add(project)
        self.db.commit()
        return self.get_project(user_id, project.id)

    def get_project(self, user_id: uuid.UUID, project_id: uuid.UUID) -> ProjectResponse:
        project = self.db.scalar(
            select(Project)
            .where(Project.id == project_id, Project.user_id == user_id)
            .options(selectinload(Project.milestones), selectinload(Project.tasks))
        )
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found.")
        return self._to_response(project)

    def update_project(
        self,
        user_id: uuid.UUID,
        project_id: uuid.UUID,
        payload: ProjectUpdateRequest,
    ) -> ProjectResponse:
        project = self.db.scalar(
            select(Project)
            .where(Project.id == project_id, Project.user_id == user_id)
            .options(selectinload(Project.milestones), selectinload(Project.tasks))
        )
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found.")

        for field in (
            "title",
            "description",
            "tech_stack",
            "github_repo_url",
            "demo_url",
            "documentation",
            "start_date",
            "target_completion_date",
            "status",
        ):
            val = getattr(payload, field)
            if val is not None:
                setattr(project, field, val)
        self.db.commit()
        return self.get_project(user_id, project.id)

    def add_task(
        self,
        user_id: uuid.UUID,
        project_id: uuid.UUID,
        payload: ProjectTaskCreateRequest,
    ) -> ProjectResponse:
        project = self.db.scalar(
            select(Project)
            .where(Project.id == project_id, Project.user_id == user_id)
            .options(selectinload(Project.tasks))
        )
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found.")
        self.db.add(
            ProjectTask(
                project_id=project.id,
                title=payload.title.strip(),
                description=payload.description.strip(),
                status=payload.status,
                priority=payload.priority,
                order_index=len(project.tasks),
            )
        )
        self.db.commit()
        return self.get_project(user_id, project.id)

    def update_task(
        self,
        user_id: uuid.UUID,
        task_id: uuid.UUID,
        payload: ProjectTaskUpdateRequest,
    ) -> ProjectResponse:
        task = self.db.scalar(
            select(ProjectTask)
            .join(Project, ProjectTask.project_id == Project.id)
            .where(ProjectTask.id == task_id, Project.user_id == user_id)
        )
        if task is None:
            raise HTTPException(status_code=404, detail="Project task not found.")
        if payload.title is not None:
            task.title = payload.title.strip()
        if payload.status is not None:
            task.status = payload.status
        if payload.priority is not None:
            task.priority = payload.priority
        self.db.commit()
        return self.get_project(user_id, task.project_id)

    def add_milestone(
        self,
        user_id: uuid.UUID,
        project_id: uuid.UUID,
        payload: ProjectMilestoneCreateRequest,
    ) -> ProjectResponse:
        project = self.db.scalar(
            select(Project)
            .where(Project.id == project_id, Project.user_id == user_id)
            .options(selectinload(Project.milestones))
        )
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found.")
        self.db.add(
            ProjectMilestone(
                project_id=project.id,
                title=payload.title.strip(),
                due_date=payload.due_date,
                order_index=len(project.milestones),
            )
        )
        self.db.commit()
        return self.get_project(user_id, project.id)

    def update_milestone(
        self,
        user_id: uuid.UUID,
        milestone_id: uuid.UUID,
        payload: ProjectMilestoneUpdateRequest,
    ) -> ProjectResponse:
        ms = self.db.scalar(
            select(ProjectMilestone)
            .join(Project, ProjectMilestone.project_id == Project.id)
            .where(ProjectMilestone.id == milestone_id, Project.user_id == user_id)
        )
        if ms is None:
            raise HTTPException(status_code=404, detail="Milestone not found.")
        if payload.is_completed is not None:
            ms.is_completed = payload.is_completed
        if payload.title is not None:
            ms.title = payload.title.strip()
        self.db.commit()
        return self.get_project(user_id, ms.project_id)

    @staticmethod
    def _to_response(p: Project) -> ProjectResponse:
        total_items = len(p.tasks) + len(p.milestones)
        done_items = sum(1 for t in p.tasks if t.status == "Completed") + sum(
            1 for m in p.milestones if m.is_completed
        )
        if p.status == "Completed":
            pct = 100.0
        elif total_items > 0:
            pct = round((done_items / total_items) * 100, 1)
        else:
            pct = 0.0

        return ProjectResponse(
            id=p.id,
            phase_id=p.phase_id,
            domain_slug=p.domain_slug,
            title=p.title,
            description=p.description,
            tech_stack=list(p.tech_stack),
            github_repo_url=p.github_repo_url,
            demo_url=p.demo_url,
            documentation=p.documentation,
            start_date=p.start_date,
            target_completion_date=p.target_completion_date,
            status=p.status,
            order_index=p.order_index,
            progress_percentage=pct,
            milestones=p.milestones,  # type: ignore[arg-type]
            tasks=p.tasks,  # type: ignore[arg-type]
        )
