"""Service layer for adaptive Daily Study Plan generation, rollover, and Study Timer."""

import uuid
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.base import utcnow
from app.models.dsa import DSAProblem
from app.models.planner import DailyPlan, DailyTask, StudySession
from app.models.project import Project, ProjectTask
from app.models.resource import LearningResource
from app.models.revision import RevisionSchedule
from app.models.roadmap import Roadmap, RoadmapPhase, Topic
from app.models.user import UserPreferences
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

    def _user_today(self, user_id: uuid.UUID) -> date:
        prefs = self.db.scalar(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        tz_name = prefs.timezone if prefs else "Asia/Kolkata"
        try:
            return datetime.now(ZoneInfo(tz_name)).date()
        except Exception:
            return date.today()

    def _active_domain(self, user_id: uuid.UUID) -> str:
        prefs = self.db.scalar(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        return prefs.active_domain_slug if prefs and prefs.active_domain_slug else "ai-engineering"

    def get_or_create_plan(
        self,
        user_id: uuid.UUID,
        target_date: Optional[date] = None,
        domain_slug: Optional[str] = None,
    ) -> DailyPlanResponse:
        plan_date = target_date or self._user_today(user_id)
        active_domain = domain_slug or self._active_domain(user_id)
        plan = self.db.scalar(
            select(DailyPlan)
            .where(DailyPlan.user_id == user_id, DailyPlan.plan_date == plan_date)
            .options(selectinload(DailyPlan.tasks))
        )

        if plan is None:
            plan = self._generate_daily_plan(user_id, plan_date, active_domain)

        return self._build_plan_response(user_id, plan, active_domain)

    def _generate_daily_plan(
        self, user_id: uuid.UUID, plan_date: date, active_domain: str = "ai-engineering"
    ) -> DailyPlan:
        seed_user_workspace(self.db, user_id)
        prefs = self.db.scalar(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        target_min = prefs.daily_study_minutes if prefs else 180
        ai_min = prefs.ai_allocation_minutes if prefs else 90
        dsa_min = prefs.dsa_allocation_minutes if prefs else 60
        proj_min = prefs.project_revision_minutes if prefs else 30

        plan = DailyPlan(
            user_id=user_id,
            plan_date=plan_date,
            target_minutes=target_min,
            ai_minutes_planned=ai_min,
            dsa_minutes_planned=dsa_min,
            project_minutes_planned=proj_min,
        )
        self.db.add(plan)
        self.db.flush()

        # Find next incomplete topic in active domain
        next_topic = self.db.scalar(
            select(Topic)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(
                Roadmap.user_id == user_id,
                Roadmap.domain_slug == active_domain,
                Topic.status != "Completed",
            )
            .order_by(RoadmapPhase.phase_number.asc(), Topic.order_index.asc())
            .limit(1)
        )

        # Find 2 recommended unsolved DSA problems
        dsa_picks = list(
            self.db.scalars(
                select(DSAProblem)
                .where(
                    DSAProblem.user_id == user_id,
                    DSAProblem.status.notin_(["Solved", "Re-solved", "Mastered"]),
                )
                .order_by(DSAProblem.attempt_count.asc(), DSAProblem.leetcode_number.asc().nulls_last())
                .limit(2)
            )
        )

        # Find active project task or due revision
        due_rev = self.db.scalar(
            select(RevisionSchedule)
            .where(
                RevisionSchedule.user_id == user_id,
                RevisionSchedule.status != "Mastered",
                RevisionSchedule.due_date <= plan_date,
            )
            .order_by(RevisionSchedule.due_date.asc())
            .limit(1)
        )
        proj_task = self.db.scalar(
            select(ProjectTask)
            .join(Project, ProjectTask.project_id == Project.id)
            .where(Project.user_id == user_id, ProjectTask.status != "Completed")
            .order_by(Project.order_index.asc(), ProjectTask.order_index.asc())
            .limit(1)
        )

        order = 0
        # Session 1: 60 min Java DSA
        dsa_titles = ", ".join(p.title for p in dsa_picks) if dsa_picks else "Practice 2 Java DSA problems"
        self.db.add(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category="dsa",
                title=f"Java DSA Practice: {dsa_titles}",
                description="Solve 2 recommended Striver A2Z / NeetCode problems in Java with complexity analysis.",
                scheduled_time="09:15",
                estimated_minutes=dsa_min,
                related_dsa_problem_id=dsa_picks[0].id if dsa_picks else None,
                order_index=order,
            )
        )
        order += 1

        # Session 2: 60 min AI Engineering learning
        ai_title = next_topic.title if next_topic else "AI Engineering Deep Dive"
        self.db.add(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category="ai",
                title=f"AI Engineering: {ai_title}",
                description=next_topic.description if next_topic else "Continue current roadmap module.",
                scheduled_time="21:30",
                estimated_minutes=min(60, ai_min),
                related_topic_id=next_topic.id if next_topic else None,
                order_index=order,
            )
        )
        order += 1

        # Session 3: 30 min AI coding exercise
        practice_desc = (
            next_topic.practice_tasks[0]
            if next_topic and next_topic.practice_tasks
            else f"Implement code exercises for {ai_title}"
        )
        self.db.add(
            DailyTask(
                daily_plan_id=plan.id,
                user_id=user_id,
                category="ai_practice",
                title=f"AI Coding Exercise: {ai_title}",
                description=practice_desc,
                scheduled_time="22:30",
                estimated_minutes=max(15, ai_min - 60),
                related_topic_id=next_topic.id if next_topic else None,
                order_index=order,
            )
        )
        order += 1

        # Session 4: 30 min Project or Revision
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

        self.db.add(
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

        # Daily checklist items
        for item in DEFAULT_CHECKLIST:
            self.db.add(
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
        return self.db.scalar(
            select(DailyPlan)
            .where(DailyPlan.id == plan.id)
            .options(selectinload(DailyPlan.tasks))
        )  # type: ignore[return-value]

    def rollover_incomplete_tasks(
        self, user_id: uuid.UUID, from_date: Optional[date] = None
    ) -> DailyPlanResponse:
        today = self._user_today(user_id)
        source_date = from_date or (today - timedelta(days=1))

        today_plan = self.db.scalar(
            select(DailyPlan)
            .where(DailyPlan.user_id == user_id, DailyPlan.plan_date == today)
            .options(selectinload(DailyPlan.tasks))
        )
        if today_plan is None:
            today_plan = self._generate_daily_plan(user_id, today)

        prev_plan = self.db.scalar(
            select(DailyPlan)
            .where(DailyPlan.user_id == user_id, DailyPlan.plan_date == source_date)
            .options(selectinload(DailyPlan.tasks))
        )
        if prev_plan is not None:
            existing_titles = {t.title for t in today_plan.tasks}
            next_idx = len(today_plan.tasks)
            for t in prev_plan.tasks:
                if t.category != "checklist" and not t.is_completed and t.title not in existing_titles:
                    self.db.add(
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
        plan = self.db.scalar(
            select(DailyPlan)
            .where(DailyPlan.user_id == user_id, DailyPlan.plan_date == plan_date)
            .options(selectinload(DailyPlan.tasks))
        )
        if plan is None:
            plan = self._generate_daily_plan(user_id, plan_date)

        task = DailyTask(
            daily_plan_id=plan.id,
            user_id=user_id,
            category=payload.category,
            title=payload.title.strip(),
            description=payload.description.strip(),
            scheduled_time=payload.scheduled_time,
            estimated_minutes=payload.estimated_minutes,
            order_index=len(plan.tasks),
        )
        self.db.add(task)
        self.db.commit()
        return self.get_or_create_plan(user_id, plan_date)

    def update_task(
        self,
        user_id: uuid.UUID,
        task_id: uuid.UUID,
        payload: DailyTaskUpdateRequest,
    ) -> DailyTaskResponse:
        task = self.db.scalar(
            select(DailyTask).where(DailyTask.id == task_id, DailyTask.user_id == user_id)
        )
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
        return DailyTaskResponse.model_validate(task)

    def start_session(
        self, user_id: uuid.UUID, payload: StudySessionStartRequest
    ) -> StudySessionResponse:
        # Auto-stop any dangling active session cleanly
        active = self.db.scalars(
            select(StudySession).where(
                StudySession.user_id == user_id, StudySession.is_active == True  # noqa: E712
            )
        )
        now = utcnow()
        for sess in active:
            self._finalize_session(sess, now, notes="", override_minutes=None)

        session = StudySession(
            user_id=user_id,
            category=payload.category,
            title=payload.title.strip(),
            started_at=now,
            is_active=True,
            topic_id=payload.topic_id,
            dsa_problem_id=payload.dsa_problem_id,
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return StudySessionResponse.model_validate(session)

    def stop_session(
        self,
        user_id: uuid.UUID,
        session_id: uuid.UUID,
        payload: StudySessionStopRequest,
    ) -> StudySessionResponse:
        session = self.db.scalar(
            select(StudySession).where(
                StudySession.id == session_id, StudySession.user_id == user_id
            )
        )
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
        return StudySessionResponse.model_validate(session)

    def get_active_session(self, user_id: uuid.UUID) -> Optional[StudySessionResponse]:
        session = self.db.scalar(
            select(StudySession)
            .where(StudySession.user_id == user_id, StudySession.is_active == True)  # noqa: E712
            .order_by(StudySession.started_at.desc())
            .limit(1)
        )
        return StudySessionResponse.model_validate(session) if session else None

    def list_sessions(
        self, user_id: uuid.UUID, limit: int = 30
    ) -> List[StudySessionResponse]:
        rows = list(
            self.db.scalars(
                select(StudySession)
                .where(StudySession.user_id == user_id)
                .order_by(StudySession.started_at.desc())
                .limit(limit)
            )
        )
        return [StudySessionResponse.model_validate(r) for r in rows]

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
            topic = self.db.scalar(select(Topic).where(Topic.id == session.topic_id))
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

        # Actual logged minutes on plan_date from StudySessions + completed task minutes
        day_start = datetime.combine(plan.plan_date, datetime.min.time(), tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        sessions = list(
            self.db.scalars(
                select(StudySession).where(
                    StudySession.user_id == user_id,
                    StudySession.started_at >= day_start,
                    StudySession.started_at < day_end,
                    StudySession.is_active == False,  # noqa: E712
                )
            )
        )
        session_minutes = sum(s.duration_minutes for s in sessions)
        task_minutes = sum(t.actual_minutes for t in tasks)
        actual_minutes = max(session_minutes, task_minutes)

        # Recommended domain topic + resources
        next_topic = self.db.scalar(
            select(Topic)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(
                Roadmap.user_id == user_id,
                Roadmap.domain_slug == active_domain,
                Topic.status != "Completed",
            )
            .order_by(RoadmapPhase.phase_number.asc(), Topic.order_index.asc())
            .limit(1)
        )
        rec_ai: Optional[RecommendedAIItem] = None
        if next_topic is not None:
            phase = self.db.scalar(
                select(RoadmapPhase).where(RoadmapPhase.id == next_topic.phase_id)
            )
            phase_res = list(
                self.db.scalars(
                    select(LearningResource).where(
                        LearningResource.user_id == user_id,
                        LearningResource.phase_id == next_topic.phase_id,
                    )
                )
            )
            udemy = next((r.url for r in phase_res if "Udemy" in r.platform), "")
            yt = next((r.url for r in phase_res if "YouTube" in r.platform), "")
            docs = next((r.url for r in phase_res if r.resource_type == "Documentation"), "")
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

        # Recommended 2 DSA problems
        dsa_rows = list(
            self.db.scalars(
                select(DSAProblem)
                .where(
                    DSAProblem.user_id == user_id,
                    DSAProblem.status.notin_(["Solved", "Re-solved", "Mastered"]),
                )
                .options(selectinload(DSAProblem.source_mappings))
                .order_by(DSAProblem.attempt_count.asc(), DSAProblem.leetcode_number.asc().nulls_last())
                .limit(2)
            )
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
