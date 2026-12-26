"""Idempotent database seeders for All-Domain Roadmaps, Resources, DSA, Projects, and Reminders."""

from collections import defaultdict
import uuid
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.resource import LearningResource
from app.models.roadmap import Module, Roadmap, RoadmapPhase, Subtopic, Topic
from app.seeds.dsa_importer import seed_dsa_problems
from app.seeds.multi_domain_roadmaps import DOMAIN_ROADMAPS
from app.seeds.resources_data import (
    SEED_RESOURCES,
    UPGRADED_RESOURCE_URLS,
    validate_resource_url,
)
from app.seeds.roadmap_data import ROADMAP_PHASES


def _score_roadmap(rm: Roadmap) -> Tuple[int, int]:
    """Rank duplicate roadmaps so we preserve the copy with the most user progress."""
    progress = 0
    for ph in rm.phases:
        for mod in ph.modules:
            for t in mod.topics:
                if t.status != "Not Started" or t.actual_minutes_spent > 0 or t.personal_notes:
                    progress += 1
    return (progress, len(rm.phases))


def _deduplicate_user_roadmaps(db: Session, user_id: uuid.UUID) -> bool:
    """Remove duplicate Roadmap rows per (user_id, domain_slug), preserving user progress."""
    roadmaps = list(
        db.scalars(
            select(Roadmap)
            .where(Roadmap.user_id == user_id)
            .options(
                selectinload(Roadmap.phases)
                .selectinload(RoadmapPhase.modules)
                .selectinload(Module.topics)
            )
        )
    )
    by_slug: Dict[str, List[Roadmap]] = defaultdict(list)
    for rm in roadmaps:
        by_slug[rm.domain_slug].append(rm)

    changed = False
    for group in by_slug.values():
        if len(group) <= 1:
            continue
        group_sorted = sorted(group, key=_score_roadmap, reverse=True)
        keeper = group_sorted[0]
        keeper_phase_by_num = {ph.phase_number: ph.id for ph in keeper.phases}

        for dup in group_sorted[1:]:
            dup_phase_map = {ph.id: ph.phase_number for ph in dup.phases}
            if dup_phase_map:
                dup_resources = list(
                    db.scalars(
                        select(LearningResource).where(
                            LearningResource.user_id == user_id,
                            LearningResource.phase_id.in_(list(dup_phase_map.keys())),
                        )
                    )
                )
                for res in dup_resources:
                    ph_num = dup_phase_map.get(res.phase_id) if res.phase_id else None
                    res.phase_id = keeper_phase_by_num.get(ph_num) if ph_num else None
            db.delete(dup)
            changed = True
    if changed:
        db.flush()
    return changed


def _deduplicate_user_resources(db: Session, user_id: uuid.UUID) -> bool:
    """Collapse duplicate LearningResource rows sharing (phase_id, normalized url)."""
    rows = list(
        db.scalars(
            select(LearningResource)
            .where(LearningResource.user_id == user_id)
            .order_by(LearningResource.created_at.asc())
        )
    )
    seen: Dict[Tuple[Optional[uuid.UUID], str], LearningResource] = {}
    changed = False
    for res in rows:
        key = (res.phase_id, res.url.strip().rstrip("/"))
        existing = seen.get(key)
        if existing is None:
            seen[key] = res
            continue
        # Preserve bookmark, rating, or completion metadata before deleting duplicate row.
        if res.is_bookmarked and not existing.is_bookmarked:
            existing.is_bookmarked = True
        if res.personal_rating and not existing.personal_rating:
            existing.personal_rating = res.personal_rating
        if res.completion_status != "Not Started" and existing.completion_status == "Not Started":
            existing.completion_status = res.completion_status
        db.delete(res)
        changed = True
    if changed:
        db.flush()
    return changed


def _seed_single_roadmap(
    db: Session,
    user_id: uuid.UUID,
    domain_slug: str,
    title: str,
    target_role: str,
    description: str,
    duration_months: int,
    phases_def: List[Dict[str, Any]],
) -> Dict[int, RoadmapPhase]:
    existing_roadmap = db.scalars(
        select(Roadmap).where(
            Roadmap.user_id == user_id,
            Roadmap.domain_slug == domain_slug,
        )
    ).first()
    phase_by_number: Dict[int, RoadmapPhase] = {}

    if existing_roadmap is not None:
        existing_roadmap.title = title
        existing_roadmap.description = description
        existing_roadmap.duration_months = duration_months
        for ph in db.scalars(
            select(RoadmapPhase)
            .where(RoadmapPhase.roadmap_id == existing_roadmap.id)
            .options(selectinload(RoadmapPhase.modules).selectinload(Module.topics))
        ):
            phase_by_number[ph.phase_number] = ph

        # Non-destructively append any newly added phases/topics from syllabus updates.
        for phase_def in phases_def:
            ph_num = phase_def["phase_number"]
            phase = phase_by_number.get(ph_num)
            if phase is None:
                phase = RoadmapPhase(
                    roadmap_id=existing_roadmap.id,
                    phase_number=ph_num,
                    title=phase_def["title"],
                    description=phase_def["description"],
                    project_assignment=phase_def["project_assignment"],
                )
                db.add(phase)
                db.flush()
                phase_by_number[ph_num] = phase
                topic_order = 0
                for mod_idx, mod_def in enumerate(phase_def["modules"]):
                    module = Module(
                        phase_id=phase.id,
                        title=mod_def["title"],
                        description=mod_def["description"],
                        order_index=mod_idx,
                    )
                    db.add(module)
                    db.flush()
                    for t_title, difficulty, est_min, prereqs, practice_tasks, subtopics in mod_def["topics"]:
                        topic = Topic(
                            phase_id=phase.id,
                            module_id=module.id,
                            title=t_title,
                            description=f"{t_title} — core concepts, implementation patterns, and interview prep for {phase.title}.",
                            difficulty=difficulty,
                            estimated_minutes=est_min,
                            prerequisites=prereqs,
                            practice_tasks=practice_tasks,
                            project_assignment=phase.project_assignment,
                            status="Not Started",
                            actual_minutes_spent=0,
                            revision_status="None",
                            order_index=topic_order,
                        )
                        db.add(topic)
                        db.flush()
                        topic_order += 1
                        for sub_idx, sub_title in enumerate(subtopics):
                            db.add(
                                Subtopic(
                                    topic_id=topic.id,
                                    title=sub_title,
                                    is_completed=False,
                                    order_index=sub_idx,
                                )
                            )
        return phase_by_number

    roadmap = Roadmap(
        user_id=user_id,
        domain_slug=domain_slug,
        target_role=target_role,
        title=title,
        description=description,
        duration_months=duration_months,
    )
    db.add(roadmap)
    db.flush()

    for phase_def in phases_def:
        phase = RoadmapPhase(
            roadmap_id=roadmap.id,
            phase_number=phase_def["phase_number"],
            title=phase_def["title"],
            description=phase_def["description"],
            project_assignment=phase_def["project_assignment"],
        )
        db.add(phase)
        db.flush()
        phase_by_number[phase.phase_number] = phase

        topic_order = 0
        for mod_idx, mod_def in enumerate(phase_def["modules"]):
            module = Module(
                phase_id=phase.id,
                title=mod_def["title"],
                description=mod_def["description"],
                order_index=mod_idx,
            )
            db.add(module)
            db.flush()

            for t_title, difficulty, est_min, prereqs, practice_tasks, subtopics in mod_def["topics"]:
                topic = Topic(
                    phase_id=phase.id,
                    module_id=module.id,
                    title=t_title,
                    description=f"{t_title} — core concepts, implementation patterns, and interview prep for {phase.title}.",
                    difficulty=difficulty,
                    estimated_minutes=est_min,
                    prerequisites=prereqs,
                    practice_tasks=practice_tasks,
                    project_assignment=phase.project_assignment,
                    status="Not Started",
                    actual_minutes_spent=0,
                    revision_status="None",
                    order_index=topic_order,
                )
                db.add(topic)
                db.flush()
                topic_order += 1

                for sub_idx, sub_title in enumerate(subtopics):
                    db.add(
                        Subtopic(
                            topic_id=topic.id,
                            title=sub_title,
                            is_completed=False,
                            order_index=sub_idx,
                        )
                    )

    return phase_by_number


def seed_roadmap_and_resources(db: Session, user_id: uuid.UUID) -> Roadmap:
    """Seed AI Engineering + 9 other engineering domain roadmaps and all resources idempotently."""
    _deduplicate_user_roadmaps(db, user_id)

    ai_phases = _seed_single_roadmap(
        db=db,
        user_id=user_id,
        domain_slug="ai-engineering",
        title="6-Month AI Engineering & GenAI Mastery Roadmap",
        target_role="AI Engineer / Generative AI Engineer",
        description="Structured 7-phase progression from Python & FastAPI to ML, PyTorch, LLMs, RAG, LangGraph Agents, and Production AI.",
        duration_months=6,
        phases_def=ROADMAP_PHASES,
    )

    existing_resources = list(
        db.scalars(
            select(LearningResource).where(LearningResource.user_id == user_id)
        )
    )
    existing_urls = set()
    for res in existing_resources:
        upgrade = UPGRADED_RESOURCE_URLS.get(res.url)
        if upgrade:
            res.url = upgrade["url"]
            res.title = upgrade["title"]
            res.notes = upgrade["notes"]
            res.url_verified, res.verification_note = validate_resource_url(res.url)
        existing_urls.add(res.url)

    _deduplicate_user_resources(db, user_id)
    existing_resources = list(
        db.scalars(
            select(LearningResource).where(LearningResource.user_id == user_id)
        )
    )
    existing_keys = {(r.phase_id, r.url.strip().rstrip("/")) for r in existing_resources}

    # AI Engineering & DSA resources
    for res_def in SEED_RESOURCES:
        norm_url = res_def["url"].strip().rstrip("/")
        phase_num = res_def["phase_number"]
        phase = ai_phases.get(phase_num) if phase_num is not None else None
        p_id = phase.id if phase else None
        if (p_id, norm_url) in existing_keys:
            continue
        verified, note = validate_resource_url(res_def["url"])
        db.add(
            LearningResource(
                user_id=user_id,
                phase_id=p_id,
                topic_id=None,
                title=res_def["title"],
                url=res_def["url"],
                platform=res_def["platform"],
                resource_type=res_def["resource_type"],
                completion_status="Not Started",
                is_bookmarked=False,
                url_verified=verified,
                verification_note=note,
                notes=res_def["notes"],
            )
        )
        existing_keys.add((p_id, norm_url))

    # Additional 9 engineering domains + their phase resources
    for dom in DOMAIN_ROADMAPS:
        dom_phases = _seed_single_roadmap(
            db=db,
            user_id=user_id,
            domain_slug=dom["domain_slug"],
            title=dom["title"],
            target_role=dom["target_role"],
            description=dom["description"],
            duration_months=dom["duration_months"],
            phases_def=dom["phases"],
        )
        for ph_def in dom["phases"]:
            ph_obj = dom_phases.get(ph_def["phase_number"])
            p_id = ph_obj.id if ph_obj else None
            for r_title, r_url, r_platform, r_type, r_notes in ph_def.get("resources", []):
                norm_url = r_url.strip().rstrip("/")
                if (p_id, norm_url) in existing_keys:
                    continue
                verified, note = validate_resource_url(r_url)
                db.add(
                    LearningResource(
                        user_id=user_id,
                        phase_id=p_id,
                        topic_id=None,
                        title=r_title,
                        url=r_url,
                        platform=r_platform,
                        resource_type=r_type,
                        completion_status="Not Started",
                        is_bookmarked=False,
                        url_verified=verified,
                        verification_note=note,
                        notes=r_notes,
                    )
                )
                existing_keys.add((p_id, norm_url))

    _deduplicate_user_resources(db, user_id)
    db.commit()
    ai_roadmap = db.scalars(
        select(Roadmap).where(
            Roadmap.user_id == user_id,
            Roadmap.domain_slug == "ai-engineering",
        )
    ).first()
    return ai_roadmap  # type: ignore[return-value]


def seed_user_workspace(db: Session, user_id: uuid.UUID) -> None:
    """Seed all curriculum modules for a user idempotently."""
    from app.services.backend_roadmap_service import BackendRoadmapService
    from app.services.notification_service import NotificationService
    from app.services.project_service import ProjectService

    seed_roadmap_and_resources(db, user_id)
    seed_dsa_problems(db, user_id)
    NotificationService(db).ensure_default_rules(user_id)
    ProjectService(db).seed_projects(user_id)
    BackendRoadmapService(db)._ensure_seeded(user_id)
