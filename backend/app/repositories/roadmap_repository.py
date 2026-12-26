"""Data access repository for Roadmaps, Phases, Modules, Topics, Subtopics, and Learning Resources."""

import uuid
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.resource import LearningResource
from app.models.roadmap import Module, Roadmap, RoadmapPhase, Subtopic, Topic


class RoadmapRepository:
    """Encapsulates all SQLAlchemy persistence operations for roadmaps and learning resources."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def count_roadmaps(self, user_id: uuid.UUID) -> int:
        return int(
            self.db.scalar(select(func.count(Roadmap.id)).where(Roadmap.user_id == user_id))
            or 0
        )

    def has_legacy_channel_resources(self, user_id: uuid.UUID) -> bool:
        return (
            self.db.scalar(
                select(LearningResource.id)
                .where(
                    LearningResource.user_id == user_id,
                    LearningResource.url.like("%youtube.com/@%"),
                )
                .limit(1)
            )
            is not None
        )

    def has_duplicate_roadmaps_or_resources(self, user_id: uuid.UUID) -> bool:
        dup_rm = self.db.scalar(
            select(Roadmap.id)
            .where(Roadmap.user_id == user_id)
            .group_by(Roadmap.domain_slug)
            .having(func.count(Roadmap.id) > 1)
            .limit(1)
        )
        if dup_rm is not None:
            return True
        dup_res = self.db.scalar(
            select(LearningResource.id)
            .where(LearningResource.user_id == user_id)
            .group_by(LearningResource.phase_id, LearningResource.url)
            .having(func.count(LearningResource.id) > 1)
            .limit(1)
        )
        if dup_res is not None:
            return True
        # Backfill check: ensure updated phases (e.g. system-design Phase 3, AI Phase 7 resources) exist.
        sd_rm = self.db.scalars(
            select(Roadmap)
            .where(Roadmap.user_id == user_id, Roadmap.domain_slug == "system-design")
            .options(selectinload(Roadmap.phases))
        ).first()
        if sd_rm is not None and len(sd_rm.phases) < 3:
            return True
        ai_rm = self.db.scalars(
            select(Roadmap)
            .where(Roadmap.user_id == user_id, Roadmap.domain_slug == "ai-engineering")
            .options(selectinload(Roadmap.phases))
        ).first()
        if ai_rm is not None:
            ph7 = next((p for p in ai_rm.phases if p.phase_number == 7), None)
            if ph7 is not None:
                ph7_res_cnt = self.db.scalar(
                    select(func.count(LearningResource.id)).where(
                        LearningResource.user_id == user_id,
                        LearningResource.phase_id == ph7.id,
                    )
                )
                if not ph7_res_cnt:
                    return True
        return False

    def list_roadmaps_with_topics(self, user_id: uuid.UUID) -> List[Roadmap]:
        return list(
            self.db.scalars(
                select(Roadmap)
                .where(Roadmap.user_id == user_id)
                .options(
                    selectinload(Roadmap.phases)
                    .selectinload(RoadmapPhase.modules)
                    .selectinload(Module.topics)
                )
                .execution_options(populate_existing=True)
            )
        )

    def get_roadmap_by_domain(
        self, user_id: uuid.UUID, domain_slug: str
    ) -> Optional[Roadmap]:
        return self.db.scalar(
            select(Roadmap)
            .where(Roadmap.user_id == user_id, Roadmap.domain_slug == domain_slug)
            .options(
                selectinload(Roadmap.phases)
                .selectinload(RoadmapPhase.modules)
                .selectinload(Module.topics)
                .selectinload(Topic.subtopics)
            )
            .execution_options(populate_existing=True)
        )

    def get_phase_by_id(
        self, user_id: uuid.UUID, phase_id: uuid.UUID
    ) -> Optional[RoadmapPhase]:
        return self.db.scalar(
            select(RoadmapPhase)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(RoadmapPhase.id == phase_id, Roadmap.user_id == user_id)
            .options(
                selectinload(RoadmapPhase.modules)
                .selectinload(Module.topics)
                .selectinload(Topic.subtopics)
            )
            .execution_options(populate_existing=True)
        )

    def get_phase_plain(self, phase_id: uuid.UUID) -> Optional[RoadmapPhase]:
        return self.db.scalar(select(RoadmapPhase).where(RoadmapPhase.id == phase_id))

    def get_topic_by_id(
        self, user_id: uuid.UUID, topic_id: uuid.UUID
    ) -> Optional[Topic]:
        return self.db.scalar(
            select(Topic)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(Topic.id == topic_id, Roadmap.user_id == user_id)
            .options(selectinload(Topic.subtopics))
            .execution_options(populate_existing=True)
        )

    def get_topic_plain(self, topic_id: uuid.UUID) -> Optional[Topic]:
        return self.db.scalar(
            select(Topic)
            .where(Topic.id == topic_id)
            .options(selectinload(Topic.subtopics))
            .execution_options(populate_existing=True)
        )

    def get_next_incomplete_topic(
        self, user_id: uuid.UUID, domain_slug: str
    ) -> Optional[Topic]:
        return self.db.scalar(
            select(Topic)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(
                Roadmap.user_id == user_id,
                Roadmap.domain_slug == domain_slug,
                Topic.status != "Completed",
            )
            .order_by(RoadmapPhase.phase_number.asc(), Topic.order_index.asc())
            .limit(1)
        )

    def get_subtopic_by_id(
        self, user_id: uuid.UUID, subtopic_id: uuid.UUID
    ) -> Optional[Subtopic]:
        return self.db.scalar(
            select(Subtopic)
            .join(Topic, Subtopic.topic_id == Topic.id)
            .join(RoadmapPhase, Topic.phase_id == RoadmapPhase.id)
            .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
            .where(Subtopic.id == subtopic_id, Roadmap.user_id == user_id)
        )

    def list_phase_domain_pairs(
        self, user_id: uuid.UUID
    ) -> List[Tuple[RoadmapPhase, Roadmap]]:
        return list(
            self.db.execute(
                select(RoadmapPhase, Roadmap)
                .join(Roadmap, RoadmapPhase.roadmap_id == Roadmap.id)
                .where(Roadmap.user_id == user_id)
            )
        )  # type: ignore[return-value]

    def list_resources(
        self,
        user_id: uuid.UUID,
        phase_id: Optional[uuid.UUID] = None,
        phase_ids_in: Optional[List[uuid.UUID]] = None,
        dsa_only: bool = False,
        resource_type: Optional[str] = None,
        platform: Optional[str] = None,
        bookmarked: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> List[LearningResource]:
        stmt = select(LearningResource).where(LearningResource.user_id == user_id)
        if phase_id is not None:
            stmt = stmt.where(LearningResource.phase_id == phase_id)
        if dsa_only:
            stmt = stmt.where(LearningResource.phase_id == None)  # noqa: E711
        elif phase_ids_in is not None:
            stmt = stmt.where(LearningResource.phase_id.in_(phase_ids_in))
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
        return list(self.db.scalars(stmt))

    def list_resource_urls(self, user_id: uuid.UUID) -> List[str]:
        return list(
            self.db.scalars(
                select(LearningResource.url).where(LearningResource.user_id == user_id)
            )
        )

    def get_resource_by_id(
        self, user_id: uuid.UUID, resource_id: uuid.UUID
    ) -> Optional[LearningResource]:
        return self.db.scalar(
            select(LearningResource).where(
                LearningResource.id == resource_id,
                LearningResource.user_id == user_id,
            )
        )

    def add_resource(self, resource: LearningResource) -> LearningResource:
        self.db.add(resource)
        return resource

    def delete_resource(self, resource: LearningResource) -> None:
        self.db.delete(resource)

    def add_topic(self, topic: Topic) -> Topic:
        self.db.add(topic)
        return topic

    def delete_topic(self, topic: Topic) -> None:
        self.db.delete(topic)
