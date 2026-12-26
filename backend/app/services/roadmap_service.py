"""Business Logic Layer: Roadmap Service delegating persistence strictly to RoadmapRepository & ProgressRepository."""

import uuid
from datetime import timedelta
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.redis_client import cache
from app.models.base import utcnow
from app.models.resource import LearningResource
from app.models.revision import RevisionSchedule
from app.models.roadmap import RoadmapPhase, Topic
from app.repositories.progress_repository import ProgressRepository
from app.repositories.roadmap_repository import RoadmapRepository
from app.schemas.roadmap import (
    DomainRoadmapSummary,
    ModuleResponse,
    PhaseDetailResponse,
    PhaseSummaryResponse,
    ResourceCreateRequest,
    ResourceResponse,
    ResourceUpdateRequest,
    RoadmapResponse,
    TopicCreateRequest,
    TopicResponse,
    TopicUpdateRequest,
)
from app.seeds.multi_domain_roadmaps import DOMAIN_ROADMAPS
from app.seeds.resources_data import validate_resource_url
from app.seeds.seed_runner import seed_roadmap_and_resources
from app.services.time_utils import get_user_local_date


class RoadmapService:
    """Queries and mutates roadmap hierarchy and learning resources."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = RoadmapRepository(db)
        self.progress_repo = ProgressRepository(db)

    def _ensure_seeded(self, user_id: uuid.UUID) -> None:
        existing_count = self.repo.count_roadmaps(user_id)
        has_legacy = self.repo.has_legacy_channel_resources(user_id)
        has_dups = self.repo.has_duplicate_roadmaps_or_resources(user_id)
        if not existing_count or existing_count < (1 + len(DOMAIN_ROADMAPS)) or has_legacy or has_dups:
            seed_roadmap_and_resources(self.db, user_id)

    def list_domain_roadmaps(self, user_id: uuid.UUID) -> List[DomainRoadmapSummary]:
        self._ensure_seeded(user_id)
        roadmaps = self.repo.list_roadmaps_with_topics(user_id)
        summaries: List[DomainRoadmapSummary] = []
        seen_slugs = set()
        for rm in roadmaps:
            if rm.domain_slug in seen_slugs:
                continue
            seen_slugs.add(rm.domain_slug)
            total = 0
            completed = 0
            for ph in rm.phases:
                for mod in ph.modules:
                    for t in mod.topics:
                        total += 1
                        if t.status == "Completed":
                            completed += 1
            pct = round((completed / total) * 100, 1) if total > 0 else 0.0
            summaries.append(
                DomainRoadmapSummary(
                    id=rm.id,
                    domain_slug=rm.domain_slug,
                    target_role=rm.target_role,
                    title=rm.title,
                    description=rm.description,
                    duration_months=rm.duration_months,
                    phases_count=len(rm.phases),
                    total_topics=total,
                    completed_topics=completed,
                    progress_percentage=pct,
                )
            )
        summaries.sort(key=lambda s: (0 if s.domain_slug == "ai-engineering" else 1, s.title))
        return summaries

    def get_active_roadmap(
        self, user_id: uuid.UUID, domain_slug: str = "ai-engineering"
    ) -> RoadmapResponse:
        self._ensure_seeded(user_id)
        roadmap = self.repo.get_roadmap_by_domain(user_id, domain_slug)
        if roadmap is None:
            raise HTTPException(status_code=404, detail="Roadmap not found.")

        phase_details: List[PhaseDetailResponse] = []
        total_topics = 0
        completed_topics = 0

        for phase in sorted(roadmap.phases, key=lambda p: p.phase_number):
            detail = self._build_phase_detail(phase)
            phase_details.append(detail)
            total_topics += detail.total_topics
            completed_topics += detail.completed_topics

        pct = round((completed_topics / total_topics) * 100, 1) if total_topics > 0 else 0.0
        return RoadmapResponse(
            id=roadmap.id,
            domain_slug=roadmap.domain_slug,
            target_role=roadmap.target_role,
            title=roadmap.title,
            description=roadmap.description,
            duration_months=roadmap.duration_months,
            total_topics=total_topics,
            completed_topics=completed_topics,
            progress_percentage=pct,
            phases=phase_details,
        )

    def list_phases(self, user_id: uuid.UUID) -> List[PhaseSummaryResponse]:
        roadmap = self.get_active_roadmap(user_id)
        return [
            PhaseSummaryResponse(
                id=p.id,
                phase_number=p.phase_number,
                title=p.title,
                description=p.description,
                project_assignment=p.project_assignment,
                total_topics=p.total_topics,
                completed_topics=p.completed_topics,
                in_progress_topics=p.in_progress_topics,
                progress_percentage=p.progress_percentage,
                total_estimated_minutes=p.total_estimated_minutes,
                actual_minutes_spent=p.actual_minutes_spent,
            )
            for p in roadmap.phases
        ]

    def get_phase(self, user_id: uuid.UUID, phase_id: uuid.UUID) -> PhaseDetailResponse:
        phase = self.repo.get_phase_by_id(user_id, phase_id)
        if phase is None:
            raise HTTPException(status_code=404, detail="Phase not found.")
        return self._build_phase_detail(phase)

    def update_topic(
        self,
        user_id: uuid.UUID,
        topic_id: uuid.UUID,
        payload: TopicUpdateRequest,
    ) -> TopicResponse:
        topic = self.repo.get_topic_by_id(user_id, topic_id)
        if topic is None:
            raise HTTPException(status_code=404, detail="Topic not found.")

        previous_status = topic.status
        if payload.status is not None:
            topic.status = payload.status
            if payload.status == "Completed" and topic.completed_at is None:
                topic.completed_at = utcnow()
                self._ensure_topic_revision(user_id, topic)
            elif payload.status != "Completed":
                topic.completed_at = None
        if payload.actual_minutes_spent is not None:
            topic.actual_minutes_spent = payload.actual_minutes_spent
        if payload.add_minutes is not None:
            topic.actual_minutes_spent += payload.add_minutes
        if payload.personal_notes is not None:
            topic.personal_notes = payload.personal_notes
        if payload.revision_status is not None:
            topic.revision_status = payload.revision_status
        elif payload.status == "Completed" and previous_status != "Completed":
            topic.revision_status = "Scheduled (Day 1)"

        self.db.commit()
        self.db.refresh(topic)
        cache.delete(f"dash_stats:{user_id}")
        return TopicResponse.model_validate(topic)

    def create_topic(
        self, user_id: uuid.UUID, payload: TopicCreateRequest
    ) -> TopicResponse:
        phase = self.repo.get_phase_by_id(user_id, payload.phase_id)
        if phase is None:
            raise HTTPException(status_code=404, detail="Roadmap phase not found.")
        modules_sorted = sorted(phase.modules, key=lambda m: m.order_index)
        if not modules_sorted:
            raise HTTPException(status_code=400, detail="Phase has no modules.")
        target_mod = next(
            (m for m in modules_sorted if m.id == payload.module_id),
            modules_sorted[0],
        )
        next_order = max((t.order_index for t in target_mod.topics), default=-1) + 1
        topic = Topic(
            phase_id=phase.id,
            module_id=target_mod.id,
            title=payload.title.strip(),
            description=payload.description.strip(),
            difficulty=payload.difficulty,
            estimated_minutes=payload.estimated_minutes,
            prerequisites=[],
            practice_tasks=[payload.practice_task.strip()] if payload.practice_task.strip() else [],
            project_assignment="",
            status="Not Started",
            order_index=next_order,
        )
        self.repo.add_topic(topic)
        self.db.commit()
        self.db.refresh(topic)
        cache.delete(f"dash_stats:{user_id}")
        return TopicResponse.model_validate(topic)

    def delete_topic(self, user_id: uuid.UUID, topic_id: uuid.UUID) -> None:
        topic = self.repo.get_topic_by_id(user_id, topic_id)
        if topic is None:
            raise HTTPException(status_code=404, detail="Topic not found.")
        self.repo.delete_topic(topic)
        self.db.commit()
        cache.delete(f"dash_stats:{user_id}")

    def toggle_subtopic(
        self,
        user_id: uuid.UUID,
        subtopic_id: uuid.UUID,
        is_completed: bool,
    ) -> TopicResponse:
        subtopic = self.repo.get_subtopic_by_id(user_id, subtopic_id)
        if subtopic is None:
            raise HTTPException(status_code=404, detail="Subtopic not found.")

        subtopic.is_completed = is_completed
        self.db.commit()

        topic = self.repo.get_topic_plain(subtopic.topic_id)
        return TopicResponse.model_validate(topic)

    def list_resources(
        self,
        user_id: uuid.UUID,
        phase_id: Optional[uuid.UUID] = None,
        domain: Optional[str] = None,
        resource_type: Optional[str] = None,
        platform: Optional[str] = None,
        bookmarked: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> List[ResourceResponse]:
        self._ensure_seeded(user_id)
        phase_domain_map: dict[uuid.UUID, tuple[str, str]] = {}
        for ph, rm in self.repo.list_phase_domain_pairs(user_id):
            phase_domain_map[ph.id] = (rm.domain_slug, rm.title)

        dsa_only = domain == "dsa"
        matching_phase_ids: Optional[List[uuid.UUID]] = None
        if domain and not dsa_only:
            matching_phase_ids = [
                pid for pid, (dslug, _) in phase_domain_map.items() if dslug == domain
            ]
            if not matching_phase_ids:
                return []

        items = self.repo.list_resources(
            user_id,
            phase_id=phase_id,
            phase_ids_in=matching_phase_ids,
            dsa_only=dsa_only,
            resource_type=resource_type,
            platform=platform,
            bookmarked=bookmarked,
            search=search,
        )
        out: List[ResourceResponse] = []
        for r in items:
            dto = ResourceResponse.model_validate(r)
            if r.phase_id and r.phase_id in phase_domain_map:
                dto.domain_slug, dto.domain_title = phase_domain_map[r.phase_id]
            elif r.phase_id is None:
                dto.domain_slug = "dsa"
                dto.domain_title = "DSA & Coding Interviews"
            out.append(dto)
        return out

    def create_resource(
        self,
        user_id: uuid.UUID,
        payload: ResourceCreateRequest,
    ) -> ResourceResponse:
        url_str = str(payload.url)
        verified, note = validate_resource_url(url_str)
        res = LearningResource(
            user_id=user_id,
            phase_id=payload.phase_id,
            topic_id=payload.topic_id,
            title=payload.title.strip(),
            url=url_str,
            platform=payload.platform.strip(),
            resource_type=payload.resource_type.strip(),
            completion_status="Not Started",
            is_bookmarked=False,
            url_verified=verified,
            verification_note=note,
            notes=payload.notes.strip(),
        )
        self.repo.add_resource(res)
        self.db.commit()
        self.db.refresh(res)
        return ResourceResponse.model_validate(res)

    def update_resource(
        self,
        user_id: uuid.UUID,
        resource_id: uuid.UUID,
        payload: ResourceUpdateRequest,
    ) -> ResourceResponse:
        res = self.repo.get_resource_by_id(user_id, resource_id)
        if res is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resource not found.",
            )
        if payload.completion_status is not None:
            res.completion_status = payload.completion_status
        if payload.personal_rating is not None:
            res.personal_rating = payload.personal_rating
        if payload.is_bookmarked is not None:
            res.is_bookmarked = payload.is_bookmarked
        if payload.notes is not None:
            res.notes = payload.notes
        self.db.commit()
        self.db.refresh(res)
        return ResourceResponse.model_validate(res)

    def delete_resource(self, user_id: uuid.UUID, resource_id: uuid.UUID) -> None:
        res = self.repo.get_resource_by_id(user_id, resource_id)
        if res is None:
            raise HTTPException(status_code=404, detail="Resource not found.")
        self.repo.delete_resource(res)
        self.db.commit()

    def _ensure_topic_revision(self, user_id: uuid.UUID, topic: Topic) -> None:
        existing = self.progress_repo.get_revision_for_topic(user_id, topic.id)
        if existing is None:
            self.progress_repo.add_revision(
                RevisionSchedule(
                    user_id=user_id,
                    item_type="topic",
                    topic_id=topic.id,
                    title=topic.title,
                    stage_index=0,
                    interval_days=1,
                    due_date=get_user_local_date(self.db, user_id) + timedelta(days=1),
                    status="Upcoming",
                )
            )

    @staticmethod
    def _build_phase_detail(phase: RoadmapPhase) -> PhaseDetailResponse:
        modules_out: List[ModuleResponse] = []
        total = 0
        completed = 0
        in_progress = 0
        est_minutes = 0
        actual_minutes = 0

        for mod in sorted(phase.modules, key=lambda m: m.order_index):
            topics_sorted = sorted(mod.topics, key=lambda t: t.order_index)
            for t in topics_sorted:
                total += 1
                est_minutes += t.estimated_minutes
                actual_minutes += t.actual_minutes_spent
                if t.status == "Completed":
                    completed += 1
                elif t.status == "In Progress":
                    in_progress += 1
            modules_out.append(
                ModuleResponse(
                    id=mod.id,
                    phase_id=mod.phase_id,
                    title=mod.title,
                    description=mod.description,
                    order_index=mod.order_index,
                    topics=[TopicResponse.model_validate(t) for t in topics_sorted],
                )
            )

        pct = round((completed / total) * 100, 1) if total > 0 else 0.0
        return PhaseDetailResponse(
            id=phase.id,
            phase_number=phase.phase_number,
            title=phase.title,
            description=phase.description,
            project_assignment=phase.project_assignment,
            total_topics=total,
            completed_topics=completed,
            in_progress_topics=in_progress,
            progress_percentage=pct,
            total_estimated_minutes=est_minutes,
            actual_minutes_spent=actual_minutes,
            modules=modules_out,
        )
