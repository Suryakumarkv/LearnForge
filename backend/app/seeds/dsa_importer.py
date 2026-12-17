"""Repeatable, deduplicating importer for Striver A2Z and NeetCode DSA sheets."""

import re
import uuid
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.dsa import DSAProblem, DSAProblemSourceMapping
from app.seeds.dsa_data import RAW_DSA_PROBLEMS, youtube_search_url
from app.seeds.striver_a2z_complete_supplement import STRIVER_A2Z_SUPPLEMENT
from app.seeds.striver_a2z_repo_data import STRIVER_REPO_PROBLEMS


def normalize_slug(text: str) -> str:
    """Normalize a LeetCode slug or problem title into a canonical slug."""
    cleaned = text.strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", "-", cleaned)
    return cleaned.strip("-")


def extract_slug_from_url(url: str) -> Optional[str]:
    """Extract LeetCode canonical slug from a LeetCode problem URL."""
    match = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", url.lower())
    if match:
        return match.group(1)
    return None


def import_dsa_records(
    db: Session,
    user_id: uuid.UUID,
    records: List[Dict[str, Any]],
) -> Tuple[int, int, int]:
    """
    Idempotently import DSA problem records without creating duplicates.

    Returns (created_problems, deduplicated_existing, mappings_added).
    """
    existing_by_slug: Dict[str, DSAProblem] = {
        p.canonical_slug: p
        for p in db.scalars(select(DSAProblem).where(DSAProblem.user_id == user_id))
    }

    created_count = 0
    dedup_count = 0
    mapping_count = 0

    for item in records:
        raw_slug = item.get("slug") or extract_slug_from_url(item.get("leetcode_url", "")) or item["title"]
        canonical_slug = normalize_slug(raw_slug)
        needs_verify = bool(item.get("needs_verify", False))
        leetcode_url = item.get("leetcode_url") or (
            "" if needs_verify else f"https://leetcode.com/problems/{canonical_slug}/"
        )

        problem = existing_by_slug.get(canonical_slug)
        if problem is None:
            channel = item.get("channel") or "NeetCode"
            yt_url = item.get("youtube_url") or youtube_search_url(item["title"], channel)
            problem = DSAProblem(
                user_id=user_id,
                canonical_slug=canonical_slug,
                title=item["title"].strip(),
                leetcode_number=item.get("lc"),
                leetcode_url=leetcode_url,
                needs_url_verification=needs_verify or (not bool(leetcode_url)),
                difficulty=item.get("difficulty", "Medium"),
                topic=item["topic"],
                subtopic=item.get("subtopic", ""),
                youtube_url=yt_url,
                youtube_channel=channel,
                status="Not Started",
                preferred_language="Java",
            )
            db.add(problem)
            db.flush()
            existing_by_slug[canonical_slug] = problem
            created_count += 1
        else:
            dedup_count += 1

        existing_sheets = {
            m.source_sheet
            for m in db.scalars(
                select(DSAProblemSourceMapping).where(
                    DSAProblemSourceMapping.problem_id == problem.id
                )
            )
        }
        is_solved = problem.status in {"Solved", "Re-solved", "Mastered"}

        for idx, sheet_def in enumerate(item.get("sheets", [])):
            sheet_name = sheet_def["sheet"]
            if sheet_name in existing_sheets:
                continue
            db.add(
                DSAProblemSourceMapping(
                    problem_id=problem.id,
                    source_sheet=sheet_name,
                    sheet_section=sheet_def.get("section", ""),
                    sheet_step=sheet_def.get("step", ""),
                    sheet_order=idx,
                    is_completed_in_sheet=is_solved,
                )
            )
            existing_sheets.add(sheet_name)
            mapping_count += 1

    db.commit()
    return created_count, dedup_count, mapping_count


def seed_dsa_problems(db: Session, user_id: uuid.UUID) -> Tuple[int, int, int]:
    """Seed unified Striver A2Z (450+ problems) + NeetCode 150 canonical records."""
    return import_dsa_records(
        db,
        user_id,
        RAW_DSA_PROBLEMS + STRIVER_REPO_PROBLEMS + STRIVER_A2Z_SUPPLEMENT,
    )
