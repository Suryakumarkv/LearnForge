"""Business Logic Layer: Study Planner Service delegating persistence to Task, Roadmap, DSA, Project, Progress & User repositories."""

import uuid
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.redis_client import cache
from app.models.base import utcnow
from app.models.planner import DailyPlan, DailyTask, StudySession
from app.repositories.dsa_repository import DSARepository
from app.repositories.progress_repository import ProgressRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.roadmap_repository import RoadmapRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.schemas.planner import (
    DailyPlanResponse,
    DailyTaskCreateRequest,
    DailyTaskResponse,
    DailyTaskUpdateRequest,
    RecommendedAIItem,
    RecommendedDSAItem,
    StudySessionResponse,
    StudySessionStartRequest,
    StudySessionStopRequest,
)
from app.seeds.seed_runner import seed_user_workspace
from app.services.time_utils import get_user_local_date

DEFAULT_CHECKLIST = [
    "Watched the lesson",
    "Understood the concept",
    "Implemented the code",
    "Practiced the topic",
    "Solved DSA problems",
    "Pushed code to GitHub",
    "Added notes",
    "Completed revision",
]


class PlannerService:
    """Generates daily learning missions, handles rollovers, and tracks live study timer sessions."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.task_repo = TaskRepository(db)
        self.roadmap_repo = RoadmapRepository(db)
        self.dsa_repo = DSARepository(db)
        self.project_repo = ProjectRepository(db)
        self.progress_repo = ProgressRepository(db)
        self.user_repo = UserRepository(db)

    def _user_today(self, user_id: uuid.UUID) -> date:
        return get_user_local_date(self.db, user_id)

    def _active_domain(self, user_id: uuid.UUID) -> str:
        user = self.user_repo.get_by_id(user_id)
        prefs = user.preferences if user else None
        return prefs.active_domain_slug if prefs and prefs.active_domain_slug else "ai-engineering"

    def _domain_short_label(self, user_id: uuid.UUID, domain_slug: str) -> str:
        rm = self.roadmap_repo.get_roadmap_by_domain(user_id, domain_slug)
        if rm and rm.title:
            return rm.title.replace(" Roadmap", "").replace(" Mastery", "").strip()
        return domain_slug.replace("-", " ").title()

    @staticmethod
    def _build_coding_task_copy(
        dsa_language: str, dsa_titles: str, domain_label: str
    ) -> tuple[str, str]:
        lang = (dsa_language or "").strip()
        if lang.lower() == "off":
            return (
                f"{domain_label}: Architecture & Concept Review",
                f"Focused review and design exercises for {domain_label}.",
            )
        if not lang or lang.lower() in {"any", "auto"}:
            return (
                f"Coding Practice: {dsa_titles}",
                "Solve 2 recommended coding interview problems in your preferred language with complexity analysis.",
            )
        return (
            f"{lang} DSA Practice: {dsa_titles}",
            f"Solve 2 recommended Striver A2Z / NeetCode problems in {lang} with complexity analysis.",
        )

    def get_or_create_plan(
        self,
        user_id: uuid.UUID,
        target_date: Optional[date] = None,
        domain_slug: Optional[str] = None,
    ) -> DailyPlanResponse:
        plan_date = target_date or self._user_today(user_id)
        active_domain = domain_slug or self._active_domain(user_id)
        plan = self.task_repo.get_daily_plan(user_id, plan_date)

        if plan is None:
            plan = self._generate_daily_plan(user_id, plan_date, active_domain)

        return self._build_plan_response(user_id, plan, active_domain)

    def _generate_daily_plan(
        self, user_id: uuid.UUID, plan_date: date, active_domain: str = "ai-engineering"
    ) -> DailyPlan:
        if self.roadmap_repo.count_roadmaps(user_id) == 0:
            seed_user_workspace(self.db, user_id)

        user = self.user_repo.get_by_id(user_id)
        prefs = user.preferences if user else None
        target_min = prefs.daily_study_minutes if prefs else 180
        ai_min = prefs.ai_allocation_minutes if prefs else 90
        dsa_min = prefs.dsa_allocation_minutes if prefs else 60
        proj_min = prefs.project_revision_minutes if prefs else 30

        plan = self.task_repo.add_daily_plan(
            DailyPlan(
                user_id=user_id,
                plan_date=plan_date,
                target_minutes=target_min,
                ai_minutes_planned=ai_min,
                dsa_minutes_planned=dsa_min,
                project_minutes_planned=proj_min,
            )
        )

        next_topic = self.roadmap_repo.get_next_incomplete_topic(user_id, active_domain)
        dsa_picks = self.dsa_repo.list_pending_recommendations(
            user_id, solved_statuses=["Solved", "Re-solved", "Mastered"], limit=2
        )
        due_rev = self.progress_repo.get_next_due_revision(user_id, plan_date)
        proj_task = self.project_repo.get_active_project_task(user_id)

        dsa_lang = prefs.dsa_language if prefs else "Any"
        domain_label = self._domain_short_label(user_id, active_domain)

        order = 0
        dsa_titles = ", ".join(p.title for p in dsa_picks) if dsa_picks else "2 recommended problems"
        coding_title, coding_desc = self._build_coding_task_copy(
            dsa_lang, dsa_titles, domain_label
        )
        self.task_repo.add_daily_task(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category="dsa",
                title=coding_title,
                description=coding_desc,
                scheduled_time="09:15",
                estimated_minutes=dsa_min,
                related_dsa_problem_id=dsa_picks[0].id if dsa_picks else None,
                order_index=order,
            )
        )
        order += 1

        topic_title = next_topic.title if next_topic else f"{domain_label} Deep Dive"
        self.task_repo.add_daily_task(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category="ai",
                title=f"{domain_label}: {topic_title}",
                description=next_topic.description if next_topic else "Continue current roadmap module.",
                scheduled_time="21:30",
                estimated_minutes=min(60, ai_min),
                related_topic_id=next_topic.id if next_topic else None,
                order_index=order,
            )
        )
        order += 1

        practice_desc = (
            next_topic.practice_tasks[0]
            if next_topic and next_topic.practice_tasks
            else f"Implement exercises for {topic_title}"
        )
        self.task_repo.add_daily_task(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category="ai_practice",
                title=f"{domain_label} Practice: {topic_title}",
                description=practice_desc,
                scheduled_time="22:30",
                estimated_minutes=max(15, ai_min - 60),
                related_topic_id=next_topic.id if next_topic else None,
                order_index=order,
            )
        )
        order += 1

        if due_rev is not None:
            s4_title = f"Spaced Repetition Review: {due_rev.title}"
            s4_cat = "revision"
            s4_desc = f"Day {due_rev.interval_days} revision due."
        elif proj_task is not None:
            s4_title = f"Project Task: {proj_task.title}"
            s4_cat = "project"
            s4_desc = proj_task.description or "Advance active portfolio project milestone."
        else:
            s4_title = "Project Build / GitHub Push & Notes"
            s4_cat = "project"
            s4_desc = "Implement a practical feature and commit progress to GitHub."

        self.task_repo.add_daily_task(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category=s4_cat,
                title=s4_title,
                description=s4_desc,
                scheduled_time="23:00",
                estimated_minutes=proj_min,
                related_project_task_id=proj_task.id if proj_task else None,
                order_index=order,
            )
        )
        order += 1

        for item in DEFAULT_CHECKLIST:
            self.task_repo.add_daily_task(
                DailyTask(
                    daily_plan_id=plan.id,
                    user_id=user_id,
                    category="checklist",
                    title=item,
                    description="",
                    scheduled_time="",
                    estimated_minutes=5,
                    order_index=order,
                )
            )
            order += 1

        self.db.commit()
        return self.task_repo.get_daily_plan(user_id, plan_date)  # type: ignore[return-value]

    def rollover_incomplete_tasks(
        self, user_id: uuid.UUID, from_date: Optional[date] = None
    ) -> DailyPlanResponse:
        today = self._user_today(user_id)
        source_date = from_date or (today - timedelta(days=1))

        today_plan = self.task_repo.get_daily_plan(user_id, today)
        if today_plan is None:
            today_plan = self._generate_daily_plan(user_id, today)

        prev_plan = self.task_repo.get_daily_plan(user_id, source_date)
        if prev_plan is not None:
            existing_titles = {t.title for t in today_plan.tasks}
            next_idx = len(today_plan.tasks)
            for t in prev_plan.tasks:
                if t.category != "checklist" and not t.is_completed and t.title not in existing_titles:
                    self.task_repo.add_daily_task(
                        DailyTask(
                            daily_plan_id=today_plan.id,
                            user_id=user_id,
                            category=t.category,
                            title=t.title,
                            description=t.description,
                            scheduled_time=t.scheduled_time,
                            estimated_minutes=t.estimated_minutes,
                            is_completed=False,
                            rolled_over_from=source_date,
                            related_topic_id=t.related_topic_id,
                            related_dsa_problem_id=t.related_dsa_problem_id,
                            related_project_task_id=t.related_project_task_id,
                            order_index=next_idx,
                        )
                    )
                    next_idx += 1
            self.db.commit()

        return self.get_or_create_plan(user_id, today)

    def add_task(
        self,
        user_id: uuid.UUID,
        plan_date: date,
        payload: DailyTaskCreateRequest,
    ) -> DailyPlanResponse:
        plan = self.task_repo.get_daily_plan(user_id, plan_date)
        if plan is None:
            plan = self._generate_daily_plan(user_id, plan_date)

        self.task_repo.add_daily_task(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category=payload.category,
                title=payload.title.strip(),
                description=payload.description.strip(),
                scheduled_time=payload.scheduled_time,
                estimated_minutes=payload.estimated_minutes,
                order_index=len(plan.tasks),
            )
        )
        self.db.commit()
        return self.get_or_create_plan(user_id, plan_date)

    def update_task(
        self,
        user_id: uuid.UUID,
        task_id: uuid.UUID,
        payload: DailyTaskUpdateRequest,
    ) -> DailyTaskResponse:
        task = self.task_repo.get_daily_task(user_id, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Daily task not found.")

        if payload.is_completed is not None:
            task.is_completed = payload.is_completed
            task.completed_at = utcnow() if payload.is_completed else None
        if payload.actual_minutes is not None:
            task.actual_minutes = payload.actual_minutes
        if payload.scheduled_time is not None:
            task.scheduled_time = payload.scheduled_time
        if payload.estimated_minutes is not None:
            task.estimated_minutes = payload.estimated_minutes
        if payload.title is not None:
            task.title = payload.title.strip()

        self.db.commit()
        self.db.refresh(task)
        cache.delete(f"dash_stats:{user_id}")
        return DailyTaskResponse.model_validate(task)

    def delete_task(self, user_id: uuid.UUID, task_id: uuid.UUID) -> None:
        task = self.task_repo.get_daily_task(user_id, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Daily task not found.")
        self.task_repo.delete_daily_task(task)
        self.db.commit()
        cache.delete(f"dash_stats:{user_id}")

    def switch_active_domain_and_refresh_plan(
        self,
        user_id: uuid.UUID,
        domain_slug: str,
        dsa_language: Optional[str] = None,
    ) -> DailyPlanResponse:
        """Persist chosen focus roadmap & coding language, refreshing uncompleted today tasks."""
        user = self.user_repo.get_by_id(user_id)
        if user and user.preferences:
            user.preferences.active_domain_slug = domain_slug
            if dsa_language is not None:
                user.preferences.dsa_language = dsa_language.strip() or "Any"

        effective_lang = (
            dsa_language
            if dsa_language is not None
            else (user.preferences.dsa_language if user and user.preferences else "Any")
        )
        domain_label = self._domain_short_label(user_id, domain_slug)

        today = self._user_today(user_id)
        plan = self.task_repo.get_daily_plan(user_id, today)
        if plan is None:
            plan = self._generate_daily_plan(user_id, today, domain_slug)
        else:
            next_topic = self.roadmap_repo.get_next_incomplete_topic(user_id, domain_slug)
            dsa_picks = self.dsa_repo.list_pending_recommendations(
                user_id, solved_statuses=["Solved", "Re-solved", "Mastered"], limit=2
            )
            dsa_titles = (
                ", ".join(p.title for p in dsa_picks) if dsa_picks else "2 recommended problems"
            )
            coding_title, coding_desc = self._build_coding_task_copy(
                effective_lang, dsa_titles, domain_label
            )

            for t in plan.tasks:
                if t.is_completed:
                    continue
                if t.category == "dsa" and t.related_dsa_problem_id is not None:
                    t.title = coding_title
                    t.description = coding_desc
                elif next_topic is not None and t.category == "ai" and t.related_topic_id is not None:
                    t.title = f"{domain_label}: {next_topic.title}"
                    t.description = next_topic.description
                    t.related_topic_id = next_topic.id
                elif (
                    next_topic is not None
                    and t.category == "ai_practice"
                    and t.related_topic_id is not None
                ):
                    t.title = f"{domain_label} Practice: {next_topic.title}"
                    t.description = (
                        next_topic.practice_tasks[0]
                        if next_topic.practice_tasks
                        else f"Implement exercises for {next_topic.title}"
                    )
                    t.related_topic_id = next_topic.id
            self.db.commit()

        cache.delete(f"dash_stats:{user_id}")
        return self.get_or_create_plan(user_id, target_date=today, domain_slug=domain_slug)

    def start_session(
        self, user_id: uuid.UUID, payload: StudySessionStartRequest
    ) -> StudySessionResponse:
        active = self.task_repo.list_active_sessions(user_id)
        now = utcnow()
        for sess in active:
            self._finalize_session(sess, now, notes="", override_minutes=None)

        session = self.task_repo.add_session(
            StudySession(
                user_id=user_id,
                category=payload.category,
                title=payload.title.strip(),
                started_at=now,
                is_active=True,
                topic_id=payload.topic_id,
                dsa_problem_id=payload.dsa_problem_id,
            )
        )
        self.db.commit()
        self.db.refresh(session)
        return StudySessionResponse.model_validate(session)

    def stop_session(
        self,
        user_id: uuid.UUID,
        session_id: uuid.UUID,
        payload: StudySessionStopRequest,
    ) -> StudySessionResponse:
        session = self.task_repo.get_session_by_id(user_id, session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Study session not found.")

        self._finalize_session(
            session,
            utcnow(),
            notes=payload.notes,
            override_minutes=payload.duration_minutes_override,
        )
        self.db.commit()
        self.db.refresh(session)
        cache.delete(f"dash_stats:{user_id}")
        return StudySessionResponse.model_validate(session)

    def get_active_session(self, user_id: uuid.UUID) -> Optional[StudySessionResponse]:
        session = self.task_repo.get_latest_active_session(user_id)
        return StudySessionResponse.model_validate(session) if session else None

    def list_sessions(
        self, user_id: uuid.UUID, limit: int = 30
    ) -> List[StudySessionResponse]:
        return [
            StudySessionResponse.model_validate(r)
            for r in self.task_repo.list_recent_sessions(user_id, limit=limit)
        ]

    def _finalize_session(
        self,
        session: StudySession,
        ended_at: datetime,
        notes: str,
        override_minutes: Optional[int],
    ) -> None:
        if not session.is_active:
            return
        started = session.started_at
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        elapsed = max(1, int((ended_at - started).total_seconds() // 60))
        duration = override_minutes if override_minutes is not None else elapsed

        session.ended_at = ended_at
        session.duration_minutes = duration
        session.is_active = False
        if notes:
            session.notes = notes

        if session.topic_id is not None:
            topic = self.roadmap_repo.get_topic_plain(session.topic_id)
            if topic is not None:
                topic.actual_minutes_spent += duration
                if topic.status == "Not Started":
                    topic.status = "In Progress"

    def _build_plan_response(
        self,
        user_id: uuid.UUID,
        plan: DailyPlan,
        active_domain: str = "ai-engineering",
    ) -> DailyPlanResponse:
        tasks = sorted(plan.tasks, key=lambda t: t.order_index)
        total = len(tasks)
        completed = sum(1 for t in tasks if t.is_completed)
        pct = round((completed / total) * 100, 1) if total > 0 else 0.0

        day_start = datetime.combine(plan.plan_date, datetime.min.time(), tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        sessions = self.task_repo.list_completed_sessions_in_range(user_id, day_start, day_end)
        session_minutes = sum(s.duration_minutes for s in sessions)
        task_minutes = sum(t.actual_minutes for t in tasks)
        actual_minutes = max(session_minutes, task_minutes)

        next_topic = self.roadmap_repo.get_next_incomplete_topic(user_id, active_domain)
        rec_ai: Optional[RecommendedAIItem] = None
        if next_topic is not None:
            phase = self.roadmap_repo.get_phase_plain(next_topic.phase_id)
            phase_res = self.roadmap_repo.list_resources(user_id, phase_id=next_topic.phase_id)
            udemy = next((r.url for r in phase_res if "Udemy" in r.platform), "")
            yt = next((r.url for r in phase_res if "YouTube" in r.platform), "")
            docs = next(
                (
                    r.url
                    for r in phase_res
                    if r.resource_type in {"Documentation", "GitHub repository", "Interactive tutorial"}
                ),
                "",
            )
            rec_ai = RecommendedAIItem(
                topic_id=next_topic.id,
                phase_title=phase.title if phase else "",
                topic_title=next_topic.title,
                practice_task=(
                    next_topic.practice_tasks[0] if next_topic.practice_tasks else ""
                ),
                udemy_url=udemy,
                youtube_url=yt,
                docs_url=docs,
            )

        dsa_rows = self.dsa_repo.list_pending_recommendations(
            user_id, solved_statuses=["Solved", "Re-solved", "Mastered"], limit=2
        )
        rec_dsa = [
            RecommendedDSAItem(
                id=p.id,
                title=p.title,
                topic=p.topic,
                difficulty=p.difficulty,
                leetcode_url=p.leetcode_url,
                youtube_url=p.youtube_url,
                status=p.status,
                sheets=[
                    "Striver A2Z" if m.source_sheet == "striver_a2z" else "NeetCode 150"
                    for m in p.source_mappings
                ],
            )
            for p in dsa_rows
        ]

        proj_task = next(
            (t.title for t in tasks if t.category in {"project", "revision"}),
            "Continue current portfolio project milestone",
        )

        return DailyPlanResponse(
            id=plan.id,
            plan_date=plan.plan_date,
            target_minutes=plan.target_minutes,
            ai_minutes_planned=plan.ai_minutes_planned,
            dsa_minutes_planned=plan.dsa_minutes_planned,
            project_minutes_planned=plan.project_minutes_planned,
            notes=plan.notes,
            completion_percentage=pct,
            completed_tasks_count=completed,
            total_tasks_count=total,
            actual_minutes_logged=actual_minutes,
            tasks=[DailyTaskResponse.model_validate(t) for t in tasks],
            recommended_ai=rec_ai,
            recommended_dsa=rec_dsa,
            recommended_project_task=proj_task,
        )


StudyPlannerService = PlannerService
