"""Service layer for Roadmap, Phases, Topics, Subtopics, and Learning Resources."""

import uuid
from datetime import timedelta
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.base import utcnow
from app.models.resource import LearningResource
from app.models.revision import RevisionSchedule
from app.models.roadmap import Module, Roadmap, RoadmapPhase, Subtopic, Topic
from app.schemas.roadmap import (
    DomainRoadmapSummary,
    ModuleResponse,
    PhaseDetailResponse,
    PhaseSummaryResponse,
    ResourceCreateRequest,
    ResourceResponse,
    ResourceUpdateRequest,
    RoadmapResponse,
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

    def _ensure_seeded(self, user_id: uuid.UUID) -> None:
        existing_count = self.db.scalar(
            select(func.count(Roadmap.id)).where(Roadmap.user_id == user_id)
        )
        has_legacy_channel = self.db.scalar(
            select(LearningResource.id)
            .where(
                LearningResource.user_id == user_id,
                LearningResource.url.like("%youtube.com/@%"),
            )
            .limit(1)
        )
        if not existing_count or existing_count < (1 + len(DOMAIN_ROADMAPS)) or has_legacy_channel is not None:
            seed_roadmap_and_resources(self.db, user_id)

    def list_domain_roadmaps(self, user_id: uuid.UUID) -> List[DomainRoadmapSummary]:
        self._ensure_seeded(user_id)
        roadmaps = list(
            self.db.scalars(
                select(Roadmap)
                .where(Roadmap.user_id == user_id)
                .options(
                    selectinload(Roadmap.phases)
                    .selectinload(RoadmapPhase.modules)
                    .selectinload(Module.topics)
                )
            )
        )
        summaries: List[DomainRoadmapSummary] = []
        for rm in roadmaps:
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
        # Keep ai-engineering first, then alphabetical
        summaries.sort(key=lambda s: (0 if s.domain_slug == "ai-engineering" else 1, s.title))
        return summaries

    def get_active_roadmap(
        self, user_id: uuid.UUID, domain_slug: str = "ai-engineering"
    ) -> RoadmapResponse:
        self._ensure_seeded(user_id)
        roadmap = self.db.scalar(
            select(Roadmap)
            .where(Roadmap.user_id == user_id, Roadmap.domain_slug == domain_slug)
            .options(
                selectinload(Roadmap.phases)
                .selectinload(RoadmapPhase.modules)
                .selectinload(Module.topics)
                .selectinload(Topic.subtopics)
            )
        )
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
        phase = self.db.scalar(
            select(RoadmapPhase)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(RoadmapPhase.id == phase_id, Roadmap.user_id == user_id)
            .options(
                selectinload(RoadmapPhase.modules)
                .selectinload(Module.topics)
                .selectinload(Topic.subtopics)
            )
        )
        if phase is None:
            raise HTTPException(status_code=404, detail="Phase not found.")
        return self._build_phase_detail(phase)

    def update_topic(
        self,
        user_id: uuid.UUID,
        topic_id: uuid.UUID,
        payload: TopicUpdateRequest,
    ) -> TopicResponse:
        topic = self.db.scalar(
            select(Topic)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(Topic.id == topic_id, Roadmap.user_id == user_id)
            .options(selectinload(Topic.subtopics))
        )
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
        return TopicResponse.model_validate(topic)

    def toggle_subtopic(
        self,
        user_id: uuid.UUID,
        subtopic_id: uuid.UUID,
        is_completed: bool,
    ) -> TopicResponse:
        subtopic = self.db.scalar(
            select(Subtopic)
            .join(Topic, Subtopic.topic_id == Topic.id)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(Subtopic.id == subtopic_id, Roadmap.user_id == user_id)
        )
        if subtopic is None:
            raise HTTPException(status_code=404, detail="Subtopic not found.")

        subtopic.is_completed = is_completed
        self.db.commit()

        topic = self.db.scalar(
            select(Topic)
            .where(Topic.id == subtopic.topic_id)
            .options(selectinload(Topic.subtopics))
        )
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
        # Map phase_id -> (domain_slug, domain_title)
        phase_domain_map: dict[uuid.UUID, tuple[str, str]] = {}
        for ph, rm in self.db.execute(
            select(RoadmapPhase, Roadmap)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(Roadmap.user_id == user_id)
        ):
            phase_domain_map[ph.id] = (rm.domain_slug, rm.title)

        stmt = select(LearningResource).where(LearningResource.user_id == user_id)
        if phase_id is not None:
            stmt = stmt.where(LearningResource.phase_id == phase_id)
        if domain:
            if domain == "dsa":
                stmt = stmt.where(LearningResource.phase_id == None)  # noqa: E711
            else:
                matching_phase_ids = [
                    pid for pid, (dslug, _) in phase_domain_map.items() if dslug == domain
                ]
                if not matching_phase_ids:
                    return []
                stmt = stmt.where(LearningResource.phase_id.in_(matching_phase_ids))
        if resource_type:
            stmt = stmt.where(LearningResource.resource_type == resource_type)
        if platform:
            stmt = stmt.where(LearningResource.platform == platform)
        if bookmarked is not None:
            stmt = stmt.where(LearningResource.is_bookmarked == bookmarked)
        if search:
            like = f"%{search.strip()}%"
            stmt = stmt.where(
                LearningResource.title.ilike(like)
                | LearningResource.notes.ilike(like)
                | LearningResource.platform.ilike(like)
            )
        stmt = stmt.order_by(LearningResource.is_bookmarked.desc(), LearningResource.title.asc())
        items = list(self.db.scalars(stmt))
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
        self.db.add(res)
        self.db.commit()
        self.db.refresh(res)
        return ResourceResponse.model_validate(res)

    def update_resource(
        self,
        user_id: uuid.UUID,
        resource_id: uuid.UUID,
        payload: ResourceUpdateRequest,
    ) -> ResourceResponse:
        res = self.db.scalar(
            select(LearningResource).where(
                LearningResource.id == resource_id,
                LearningResource.user_id == user_id,
            )
        )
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
        res = self.db.scalar(
            select(LearningResource).where(
                LearningResource.id == resource_id,
                LearningResource.user_id == user_id,
            )
        )
        if res is None:
            raise HTTPException(status_code=404, detail="Resource not found.")
        self.db.delete(res)
        self.db.commit()

    def _ensure_topic_revision(self, user_id: uuid.UUID, topic: Topic) -> None:
        existing = self.db.scalar(
            select(RevisionSchedule).where(
                RevisionSchedule.user_id == user_id,
                RevisionSchedule.topic_id == topic.id,
            )
        )
        if existing is None:
            self.db.add(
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
