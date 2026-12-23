"""Business Logic Layer: 6-Month Backend Engineering Roadmap Service delegating persistence strictly to repositories."""

import uuid
from datetime import date
from typing import Dict, List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.backend_roadmap import (
    BackendMilestone,
    BackendPlanConfig,
    BackendSkillProgress,
    DailyDeliverable,
)
from app.models.base import utcnow
from app.models.project import Project, ProjectMilestone, ProjectTask
from app.models.resource import LearningResource
from app.repositories.dsa_repository import DSARepository
from app.repositories.progress_repository import ProgressRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.roadmap_repository import RoadmapRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.backend_roadmap import (
    Backend6MRoadmapResponse,
    BackendMilestoneResponse,
    BackendPlanConfigResponse,
    BackendPlanConfigUpdateRequest,
    BackendSkillItemResponse,
    BackendSkillUpdateRequest,
    CuratedResourceView,
    DailyDeliverableCreateRequest,
    DailyDeliverableResponse,
    DailyDeliverableUpdateRequest,
    DailyDeliverablesDayResponse,
    FlagshipProjectView,
    MilestoneMonthGroup,
    MonthSequenceView,
    SkillPillarView,
    TargetStandardView,
    WeekSequenceView,
)
from app.seeds.backend_6m_data import (
    BACKEND_6M_OVERVIEW,
    BACKEND_CURATED_RESOURCES,
    BACKEND_FLAGSHIP_PROJECTS,
    JAVA_COMPANION_TRACK,
    SIX_MONTH_SEQUENCE,
    SIX_MONTH_STANDARDS,
    SKILL_MAP_PILLARS,
    THIRTY_MILESTONES,
    get_week_spec,
)
from app.seeds.resources_data import validate_resource_url
from app.services.project_service import ProjectService
from app.services.time_utils import get_user_local_date


class BackendRoadmapService:
    """Manages the 6-month Backend Engineering curriculum, 30-milestone tracker, and daily deliverables."""

    DOMAIN_SLUG = "python-fastapi-backend"

    def __init__(self, db: Session) -> None:
        self.db = db
        self.progress_repo = ProgressRepository(db)
        self.task_repo = TaskRepository(db)
        self.project_repo = ProjectRepository(db)
        self.roadmap_repo = RoadmapRepository(db)
        self.dsa_repo = DSARepository(db)

    def _ensure_seeded(self, user_id: uuid.UUID) -> BackendPlanConfig:
        today = get_user_local_date(self.db, user_id)
        changed = False

        config = self.progress_repo.get_backend_plan_config(user_id)
        if config is None:
            config = self.progress_repo.add_backend_plan_config(
                BackendPlanConfig(
                    user_id=user_id,
                    start_date=today,
                    current_week=1,
                    daily_backend_minutes=90,
                    daily_dsa_minutes=45,
                    daily_project_minutes=30,
                    daily_revision_minutes=15,
                )
            )
            changed = True

        existing_milestone_idx = set(self.progress_repo.list_backend_milestone_indices(user_id))
        for idx, mdef in enumerate(THIRTY_MILESTONES):
            if idx not in existing_milestone_idx:
                self.progress_repo.add_backend_milestone(
                    BackendMilestone(
                        user_id=user_id,
                        month_number=mdef["month"],
                        month_title=mdef["month_title"],
                        title=mdef["title"],
                        order_index=idx,
                        is_completed=False,
                    )
                )
                changed = True

        existing_skill_keys = set(self.progress_repo.list_backend_skill_keys(user_id))
        for pillar in SKILL_MAP_PILLARS:
            for i_idx, item_title in enumerate(pillar["items"]):
                item_key = f"{pillar['key']}-{i_idx:02d}"
                if item_key not in existing_skill_keys:
                    self.progress_repo.add_backend_skill(
                        BackendSkillProgress(
                            user_id=user_id,
                            section_type="skill_pillar",
                            section_key=pillar["key"],
                            item_key=item_key,
                            title=item_title,
                            is_completed=False,
                        )
                    )
                    existing_skill_keys.add(item_key)
                    changed = True

        for month_def in SIX_MONTH_SEQUENCE:
            for wk in month_def["weeks"]:
                wk_key = f"week-{wk['week_number']:02d}"
                for t_idx, topic_title in enumerate(wk["topics"]):
                    item_key = f"{wk_key}-t{t_idx:02d}"
                    if item_key not in existing_skill_keys:
                        self.progress_repo.add_backend_skill(
                            BackendSkillProgress(
                                user_id=user_id,
                                section_type="week_topic",
                                section_key=wk_key,
                                item_key=item_key,
                                title=topic_title,
                                is_completed=False,
                            )
                        )
                        existing_skill_keys.add(item_key)
                        changed = True

        for std in SIX_MONTH_STANDARDS:
            if std["key"] not in existing_skill_keys:
                self.progress_repo.add_backend_skill(
                    BackendSkillProgress(
                        user_id=user_id,
                        section_type="standard",
                        section_key=std["key"],
                        item_key=std["key"],
                        title=f"{std['skill']}: {std['target']}",
                        is_completed=False,
                    )
                )
                existing_skill_keys.add(std["key"])
                changed = True

        existing_proj_titles = set(self.project_repo.list_project_titles(user_id))
        base_proj_order = 200
        for idx, pdef in enumerate(BACKEND_FLAGSHIP_PROJECTS):
            if pdef["title"] in existing_proj_titles:
                continue
            proj = self.project_repo.add_project(
                Project(
                    user_id=user_id,
                    domain_slug=self.DOMAIN_SLUG,
                    title=pdef["title"],
                    description=pdef["description"],
                    tech_stack=pdef["tech_stack"],
                    status="To Do" if idx == 0 else "Backlog",
                    order_index=base_proj_order + idx,
                )
            )
            for m_idx, m_title in enumerate(pdef["milestones"]):
                self.project_repo.add_milestone(
                    ProjectMilestone(
                        project_id=proj.id,
                        title=m_title,
                        is_completed=False,
                        order_index=m_idx,
                    )
                )
            for t_idx, (t_title, t_status) in enumerate(pdef["tasks"]):
                self.project_repo.add_task(
                    ProjectTask(
                        project_id=proj.id,
                        title=t_title,
                        status=t_status,
                        priority="Medium",
                        order_index=t_idx,
                    )
                )
            changed = True

        existing_urls = set(self.roadmap_repo.list_resource_urls(user_id))
        for res in BACKEND_CURATED_RESOURCES:
            if res["url"] in existing_urls:
                continue
            verified, note = validate_resource_url(res["url"])
            self.roadmap_repo.add_resource(
                LearningResource(
                    user_id=user_id,
                    phase_id=None,
                    topic_id=None,
                    title=f"[Backend 6M · {res['subject']}] {res['title']}",
                    url=res["url"],
                    platform=res["platform"],
                    resource_type=res["resource_type"],
                    completion_status="Not Started",
                    is_bookmarked=False,
                    url_verified=verified,
                    verification_note=note,
                    notes=f"Recommended 6-Month Backend Engineering resource for {res['subject']}.",
                )
            )
            existing_urls.add(res["url"])
            changed = True

        if changed:
            self.db.commit()
            self.db.refresh(config)

        return config

    def get_full_roadmap(self, user_id: uuid.UUID) -> Backend6MRoadmapResponse:
        config = self._ensure_seeded(user_id)

        milestones = self.progress_repo.list_backend_milestones(user_id)
        skills = self.progress_repo.list_backend_skills(user_id)

        by_section: Dict[str, List[BackendSkillItemResponse]] = {}
        std_by_key: Dict[str, BackendSkillProgress] = {}
        pillar_completed = 0
        pillar_total = 0

        for row in skills:
            dto = BackendSkillItemResponse.model_validate(row)
            by_section.setdefault(row.section_key, []).append(dto)
            if row.section_type == "standard":
                std_by_key[row.item_key] = row
            elif row.section_type == "skill_pillar":
                pillar_total += 1
                if row.is_completed:
                    pillar_completed += 1

        ms_by_month: Dict[int, List[BackendMilestoneResponse]] = {}
        for m in milestones:
            ms_by_month.setdefault(m.month_number, []).append(
                BackendMilestoneResponse.model_validate(m)
            )

        milestone_months: List[MilestoneMonthGroup] = []
        ms_done_total = 0
        for month_num in sorted(ms_by_month.keys()):
            group = ms_by_month[month_num]
            done_cnt = sum(1 for item in group if item.is_completed)
            ms_done_total += done_cnt
            milestone_months.append(
                MilestoneMonthGroup(
                    month_number=month_num,
                    month_title=group[0].month_title,
                    completed_count=done_cnt,
                    total_count=len(group),
                    milestones=group,
                )
            )

        skill_pillars: List[SkillPillarView] = []
        for pillar in SKILL_MAP_PILLARS:
            p_items = by_section.get(pillar["key"], [])
            c_cnt = sum(1 for it in p_items if it.is_completed)
            t_cnt = len(p_items)
            skill_pillars.append(
                SkillPillarView(
                    number=pillar["number"],
                    key=pillar["key"],
                    title=pillar["title"],
                    summary=pillar["summary"],
                    completed_count=c_cnt,
                    total_count=t_cnt,
                    progress_percentage=round((c_cnt / t_cnt) * 100, 1) if t_cnt else 0.0,
                    items=p_items,
                )
            )

        months_sequence: List[MonthSequenceView] = []
        for month_def in SIX_MONTH_SEQUENCE:
            week_views: List[WeekSequenceView] = []
            m_total = 0
            m_done = 0
            for wk in month_def["weeks"]:
                wk_key = f"week-{wk['week_number']:02d}"
                w_items = by_section.get(wk_key, [])
                m_total += len(w_items)
                m_done += sum(1 for it in w_items if it.is_completed)
                week_views.append(
                    WeekSequenceView(
                        week_number=wk["week_number"],
                        label=wk["label"],
                        range=wk["range"],
                        title=wk["title"],
                        daily_backend_deliverable=wk["daily_backend_deliverable"],
                        items=w_items,
                    )
                )
            months_sequence.append(
                MonthSequenceView(
                    month=month_def["month"],
                    badge=month_def["badge"],
                    title=month_def["title"],
                    milestone=month_def["milestone"],
                    deliverable_title=month_def["deliverable_title"],
                    deliverable_items=month_def["deliverable_items"],
                    completed_topics=m_done,
                    total_topics=m_total,
                    progress_percentage=round((m_done / m_total) * 100, 1) if m_total else 0.0,
                    weeks=week_views,
                )
            )

        db_projects = self.project_repo.list_projects(user_id, domain_slug=self.DOMAIN_SLUG)
        proj_by_title = {p.title: p for p in db_projects}
        flagship_projects: List[FlagshipProjectView] = []
        for pdef in BACKEND_FLAGSHIP_PROJECTS:
            dbp = proj_by_title.get(pdef["title"])
            pct = ProjectService._to_response(dbp).progress_percentage if dbp else 0.0
            flagship_projects.append(
                FlagshipProjectView(
                    id=dbp.id if dbp else None,
                    level=pdef["level"],
                    title=pdef["title"],
                    demonstrates=pdef["demonstrates"],
                    description=pdef["description"],
                    tech_stack=pdef["tech_stack"],
                    highlights=pdef["highlights"],
                    status=dbp.status if dbp else "Backlog",
                    progress_percentage=pct,
                )
            )

        db_resources = self.roadmap_repo.list_resources(user_id)
        res_by_url = {r.url.rstrip("/"): r for r in db_resources}
        curated_resources: List[CuratedResourceView] = []
        for rdef in BACKEND_CURATED_RESOURCES:
            dbr = res_by_url.get(rdef["url"].rstrip("/"))
            curated_resources.append(
                CuratedResourceView(
                    subject=rdef["subject"],
                    title=rdef["title"],
                    url=rdef["url"],
                    platform=rdef["platform"],
                    resource_type=rdef["resource_type"],
                    completion_status=dbr.completion_status if dbr else "Not Started",
                    is_bookmarked=dbr.is_bookmarked if dbr else False,
                )
            )

        target_standards: List[TargetStandardView] = []
        for std in SIX_MONTH_STANDARDS:
            row = std_by_key.get(std["key"])
            if row:
                target_standards.append(
                    TargetStandardView(
                        id=row.id,
                        skill=std["skill"],
                        target=std["target"],
                        is_completed=row.is_completed,
                    )
                )

        today_deliverables = self.get_or_create_daily_deliverables(user_id)
        ms_total = len(milestones)

        return Backend6MRoadmapResponse(
            overview=BACKEND_6M_OVERVIEW,
            config=BackendPlanConfigResponse.model_validate(config),
            overall_milestone_progress=round((ms_done_total / ms_total) * 100, 1) if ms_total else 0.0,
            milestones_completed=ms_done_total,
            milestones_total=ms_total,
            overall_skill_progress=round((pillar_completed / pillar_total) * 100, 1) if pillar_total else 0.0,
            skills_completed=pillar_completed,
            skills_total=pillar_total,
            milestone_months=milestone_months,
            skill_pillars=skill_pillars,
            months_sequence=months_sequence,
            flagship_projects=flagship_projects,
            java_track=JAVA_COMPANION_TRACK,
            curated_resources=curated_resources,
            target_standards=target_standards,
            today_deliverables=today_deliverables,
        )

    def update_config(
        self, user_id: uuid.UUID, payload: BackendPlanConfigUpdateRequest
    ) -> BackendPlanConfigResponse:
        config = self._ensure_seeded(user_id)
        if payload.current_week is not None:
            config.current_week = payload.current_week
        if payload.daily_backend_minutes is not None:
            config.daily_backend_minutes = payload.daily_backend_minutes
        if payload.daily_dsa_minutes is not None:
            config.daily_dsa_minutes = payload.daily_dsa_minutes
        if payload.daily_project_minutes is not None:
            config.daily_project_minutes = payload.daily_project_minutes
        if payload.daily_revision_minutes is not None:
            config.daily_revision_minutes = payload.daily_revision_minutes
        self.db.commit()
        self.db.refresh(config)
        return BackendPlanConfigResponse.model_validate(config)

    def toggle_milestone(
        self, user_id: uuid.UUID, milestone_id: uuid.UUID, is_completed: bool
    ) -> BackendMilestoneResponse:
        ms = self.progress_repo.get_backend_milestone(user_id, milestone_id)
        if ms is None:
            raise HTTPException(status_code=404, detail="Backend milestone not found.")
        ms.is_completed = is_completed
        ms.completed_at = utcnow() if is_completed else None
        self.db.commit()
        self.db.refresh(ms)
        return BackendMilestoneResponse.model_validate(ms)

    def reset_milestones(self, user_id: uuid.UUID) -> Backend6MRoadmapResponse:
        self._ensure_seeded(user_id)
        for row in self.progress_repo.list_backend_milestones(user_id):
            row.is_completed = False
            row.completed_at = None
        self.db.commit()
        return self.get_full_roadmap(user_id)

    def update_skill_item(
        self, user_id: uuid.UUID, skill_id: uuid.UUID, payload: BackendSkillUpdateRequest
    ) -> BackendSkillItemResponse:
        item = self.progress_repo.get_backend_skill(user_id, skill_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Curriculum item not found.")
        if payload.is_completed is not None:
            item.is_completed = payload.is_completed
            item.completed_at = utcnow() if payload.is_completed else None
        if payload.notes is not None:
            item.notes = payload.notes
        self.db.commit()
        self.db.refresh(item)
        return BackendSkillItemResponse.model_validate(item)

    def get_or_create_daily_deliverables(
        self,
        user_id: uuid.UUID,
        target_date: Optional[date] = None,
    ) -> DailyDeliverablesDayResponse:
        config = self._ensure_seeded(user_id)
        day = target_date or get_user_local_date(self.db, user_id)

        rows = self.task_repo.list_deliverables_for_date(user_id, day)
        if not rows:
            rows = self._generate_daily_deliverables(user_id, day, config)

        spec = get_week_spec(config.current_week)
        total = len(rows)
        done = sum(1 for r in rows if r.is_completed)
        pct = round((done / total) * 100, 1) if total else 0.0
        est_mins = sum(r.estimated_minutes for r in rows)
        act_mins = sum(r.actual_minutes for r in rows)

        return DailyDeliverablesDayResponse(
            deliverable_date=day,
            current_week=config.current_week,
            current_month=spec["month"]["month"],
            week_title=spec["week"]["title"],
            month_deliverable_title=spec["month"]["deliverable_title"],
            completed_count=done,
            total_count=total,
            completion_percentage=pct,
            total_estimated_minutes=est_mins,
            total_actual_minutes=act_mins,
            items=[DailyDeliverableResponse.model_validate(r) for r in rows],
        )

    def _generate_daily_deliverables(
        self, user_id: uuid.UUID, day: date, config: BackendPlanConfig
    ) -> List[DailyDeliverable]:
        spec = get_week_spec(config.current_week)
        month_num = spec["month"]["month"]
        week_num = spec["week"]["week_number"]
        backend_deliv = spec["week"]["daily_backend_deliverable"]

        dsa_picks = self.dsa_repo.list_pending_recommendations(
            user_id, solved_statuses=["Solved", "Re-solved", "Mastered"], limit=2
        )
        dsa_names = " & ".join(p.title for p in dsa_picks) if dsa_picks else "2 medium Java DSA problems"

        proj_pair = self.project_repo.get_next_incomplete_project_task(user_id, self.DOMAIN_SLUG)
        active_proj = proj_pair[0] if proj_pair else None
        proj_task = proj_pair[1] if proj_pair else None

        due_rev = self.progress_repo.get_next_due_revision(user_id, day)

        defs = [
            {
                "track": "backend",
                "title": backend_deliv["title"],
                "description": backend_deliv["description"],
                "acceptance_criteria": backend_deliv["acceptance_criteria"],
                "estimated_minutes": config.daily_backend_minutes,
            },
            {
                "track": "dsa",
                "title": f"Java DSA Deliverable: Solve {dsa_names}",
                "description": "Implement clean optimal Java solutions from Striver A2Z / NeetCode with edge-case verification.",
                "acceptance_criteria": "Both Java solutions pass edge cases with written Time & Space complexity analysis.",
                "estimated_minutes": config.daily_dsa_minutes,
            },
            {
                "track": "project",
                "title": (
                    f"{active_proj.title}: {proj_task.title}"
                    if active_proj and proj_task
                    else f"{spec['month']['deliverable_title']} — increment & tests"
                ),
                "description": "Write production code (70% hands-on rule), add unit/API tests, and push a clean commit to GitHub.",
                "acceptance_criteria": "Feature + passing pytest tests committed to GitHub.",
                "estimated_minutes": config.daily_project_minutes,
            },
            {
                "track": "revision",
                "title": (
                    f"Revision & Architecture Notes: {due_rev.title}"
                    if due_rev
                    else f"Revision & Notes: Week {week_num} trade-offs & flashcards"
                ),
                "description": "Review why queries, requests, or workers behave the way they do under concurrency and log key takeaways.",
                "acceptance_criteria": "Written revision summary or spaced repetition check completed.",
                "estimated_minutes": config.daily_revision_minutes,
            },
        ]

        created: List[DailyDeliverable] = []
        for idx, d in enumerate(defs):
            row = self.task_repo.add_deliverable(
                DailyDeliverable(
                    user_id=user_id,
                    deliverable_date=day,
                    week_number=week_num,
                    month_number=month_num,
                    track=d["track"],
                    title=d["title"],
                    description=d["description"],
                    acceptance_criteria=d["acceptance_criteria"],
                    estimated_minutes=d["estimated_minutes"],
                    actual_minutes=0,
                    is_completed=False,
                    is_custom=False,
                    order_index=idx,
                )
            )
            created.append(row)

        self.db.commit()
        for r in created:
            self.db.refresh(r)
        return created

    def regenerate_daily_deliverables(
        self, user_id: uuid.UUID, target_date: Optional[date] = None
    ) -> DailyDeliverablesDayResponse:
        config = self._ensure_seeded(user_id)
        day = target_date or get_user_local_date(self.db, user_id)

        for row in self.task_repo.list_open_auto_deliverables_for_date(user_id, day):
            self.task_repo.delete_deliverable(row)
        self.db.commit()

        if not self.task_repo.list_deliverables_for_date(user_id, day):
            self._generate_daily_deliverables(user_id, day, config)
        return self.get_or_create_daily_deliverables(user_id, day)

    def create_deliverable(
        self, user_id: uuid.UUID, payload: DailyDeliverableCreateRequest
    ) -> DailyDeliverablesDayResponse:
        config = self._ensure_seeded(user_id)
        day = payload.deliverable_date or get_user_local_date(self.db, user_id)
        existing_count = len(self.task_repo.list_deliverables_for_date(user_id, day))
        spec = get_week_spec(config.current_week)
        self.task_repo.add_deliverable(
            DailyDeliverable(
                user_id=user_id,
                deliverable_date=day,
                week_number=config.current_week,
                month_number=spec["month"]["month"],
                track=payload.track,
                title=payload.title.strip(),
                description=payload.description.strip(),
                acceptance_criteria=payload.acceptance_criteria.strip(),
                estimated_minutes=payload.estimated_minutes,
                is_custom=True,
                order_index=existing_count,
            )
        )
        self.db.commit()
        return self.get_or_create_daily_deliverables(user_id, day)

    def update_deliverable(
        self,
        user_id: uuid.UUID,
        deliverable_id: uuid.UUID,
        payload: DailyDeliverableUpdateRequest,
    ) -> DailyDeliverableResponse:
        row = self.task_repo.get_deliverable_by_id(user_id, deliverable_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Daily deliverable not found.")

        if payload.is_completed is not None:
            row.is_completed = payload.is_completed
            row.completed_at = utcnow() if payload.is_completed else None
            if payload.is_completed and row.actual_minutes == 0 and payload.actual_minutes is None:
                row.actual_minutes = row.estimated_minutes
        if payload.actual_minutes is not None:
            row.actual_minutes = payload.actual_minutes
        if payload.proof_note is not None:
            row.proof_note = payload.proof_note
        if payload.github_url is not None:
            row.github_url = payload.github_url.strip()
        if payload.title is not None:
            row.title = payload.title.strip()

        self.db.commit()
        self.db.refresh(row)
        return DailyDeliverableResponse.model_validate(row)

    def delete_deliverable(self, user_id: uuid.UUID, deliverable_id: uuid.UUID) -> None:
        row = self.task_repo.get_deliverable_by_id(user_id, deliverable_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Daily deliverable not found.")
        self.task_repo.delete_deliverable(row)
        self.db.commit()
