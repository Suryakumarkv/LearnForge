"""Idempotent database seeders for All-Domain Roadmaps, Resources, DSA, Projects, and Reminders."""

import uuid
from typing import Any, Dict, List

from sqlalchemy import select
from sqlalchemy.orm import Session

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
    existing_roadmap = db.scalar(
        select(Roadmap).where(
            Roadmap.user_id == user_id,
            Roadmap.domain_slug == domain_slug,
        )
    )
    phase_by_number: Dict[int, RoadmapPhase] = {}

    if existing_roadmap is not None:
        for ph in db.scalars(
            select(RoadmapPhase).where(RoadmapPhase.roadmap_id == existing_roadmap.id)
        ):
            phase_by_number[ph.phase_number] = ph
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

    # AI Engineering & DSA resources
    for res_def in SEED_RESOURCES:
        if res_def["url"] in existing_urls:
            continue
        phase_num = res_def["phase_number"]
        phase = ai_phases.get(phase_num) if phase_num is not None else None
        verified, note = validate_resource_url(res_def["url"])
        db.add(
            LearningResource(
                user_id=user_id,
                phase_id=phase.id if phase else None,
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
        existing_urls.add(res_def["url"])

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
            for r_title, r_url, r_platform, r_type, r_notes in ph_def.get("resources", []):
                if r_url in existing_urls:
                    continue
                verified, note = validate_resource_url(r_url)
                db.add(
                    LearningResource(
                        user_id=user_id,
                        phase_id=ph_obj.id if ph_obj else None,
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
                existing_urls.add(r_url)

    db.commit()
    ai_roadmap = db.scalar(
        select(Roadmap).where(
            Roadmap.user_id == user_id,
            Roadmap.domain_slug == "ai-engineering",
        )
    )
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
