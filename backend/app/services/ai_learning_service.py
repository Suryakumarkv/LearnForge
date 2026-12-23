"""Business Logic Layer: AI Learning Service connecting Roadmap data with optional External AI Provider APIs."""

import json
import uuid
from typing import Any, Dict, List

import httpx
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.redis_client import cache
from app.repositories.roadmap_repository import RoadmapRepository
from app.schemas.ai_learning import (
    AIProviderStatusResponse,
    AIStudyGuideRequest,
    AIStudyGuideResponse,
)

logger = get_logger(__name__)


class AILearningService:
    """Generates structured study briefs using persisted topic data and optional AI Provider APIs."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()
        self.roadmap_repo = RoadmapRepository(db)

    def get_provider_status(self) -> AIProviderStatusResponse:
        configured = bool(
            self.settings.ai_provider_api_url.strip()
            and self.settings.ai_provider_api_key.strip()
        )
        return AIProviderStatusResponse(
            provider_configured=configured,
            provider_mode="live_api" if configured else "structured_guide",
            model=self.settings.ai_provider_model if configured else "deterministic-curriculum",
            notice=(
                "Connected to configured AI Provider API."
                if configured
                else "External AI Provider credentials unset (AI_PROVIDER_API_URL / AI_PROVIDER_API_KEY); serving structured curriculum synthesis from verified DB topics."
            ),
        )

    def generate_study_guide(
        self, user_id: uuid.UUID, payload: AIStudyGuideRequest
    ) -> AIStudyGuideResponse:
        topic = None
        if payload.topic_id is not None:
            topic = self.roadmap_repo.get_topic_by_id(user_id, payload.topic_id)
            if topic is None:
                raise HTTPException(status_code=404, detail="Topic not found.")
        else:
            topic = self.roadmap_repo.get_next_incomplete_topic(
                user_id, payload.domain_slug
            )

        if topic is None:
            raise HTTPException(
                status_code=404,
                detail="No matching roadmap topic found for study guide synthesis.",
            )

        cache_key = f"ai_guide:{user_id}:{topic.id}:{payload.focus_question.strip()[:80]}"
        cached = cache.get_json(cache_key)
        if isinstance(cached, dict):
            return AIStudyGuideResponse.model_validate(cached)

        resources = self.roadmap_repo.list_resources(user_id, phase_id=topic.phase_id)
        resource_titles = [f"{r.title} ({r.platform})" for r in resources[:4]]
        subtopic_titles = [s.title for s in topic.subtopics] or [topic.title]
        practice_tasks = list(topic.practice_tasks or []) or [
            f"Implement a minimal working example for {topic.title}."
        ]

        configured = bool(
            self.settings.ai_provider_api_url.strip()
            and self.settings.ai_provider_api_key.strip()
        )
        if configured:
            live_result = self._call_external_ai_provider(
                topic_title=topic.title,
                difficulty=topic.difficulty,
                description=topic.description,
                subtopics=subtopic_titles,
                practice_tasks=practice_tasks,
                focus_question=payload.focus_question,
                resource_titles=resource_titles,
            )
            if live_result is not None:
                cache.set_json(cache_key, live_result.model_dump(), ttl_seconds=300)
                return live_result

        # Honest deterministic curriculum guide grounded strictly in persisted DB records
        interview_qs = [
            f"Explain trade-offs, failure modes, and production usage of {topic.title}.",
            f"How do {subtopic_titles[0]} principles scale under concurrent load?",
        ]
        if payload.focus_question.strip():
            interview_qs.insert(0, f"Focus check: {payload.focus_question.strip()}")

        guide = AIStudyGuideResponse(
            provider_mode="structured_guide",
            topic_title=topic.title,
            difficulty=topic.difficulty,
            summary=topic.description
            or f"Structured engineering study plan for {topic.title}.",
            key_concepts=subtopic_titles[:6],
            hands_on_plan=practice_tasks[:5],
            interview_questions=interview_qs,
            recommended_resources=resource_titles,
        )
        cache.set_json(cache_key, guide.model_dump(), ttl_seconds=120)
        return guide

    def _call_external_ai_provider(
        self,
        topic_title: str,
        difficulty: str,
        description: str,
        subtopics: List[str],
        practice_tasks: List[str],
        focus_question: str,
        resource_titles: List[str],
    ) -> AIStudyGuideResponse | None:
        url = self.settings.ai_provider_api_url.strip().rstrip("/")
        if not url.endswith("/chat/completions"):
            url = f"{url}/chat/completions"
        prompt = (
            f"Create a concise engineering study brief in JSON with keys: "
            f"summary (str), key_concepts (list[str]), hands_on_plan (list[str]), "
            f"interview_questions (list[str]). Topic: {topic_title} ({difficulty}). "
            f"Description: {description}. Subtopics: {subtopics}. "
            f"Focus question: {focus_question or 'General mastery'}."
        )
        try:
            with httpx.Client(timeout=15.0) as client:
                res = client.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.settings.ai_provider_api_key.strip()}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.settings.ai_provider_model,
                        "messages": [
                            {"role": "system", "content": "Respond with valid JSON only."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.3,
                    },
                )
                res.raise_for_status()
                body: Dict[str, Any] = res.json()
                content = body["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                return AIStudyGuideResponse(
                    provider_mode="live_api",
                    topic_title=topic_title,
                    difficulty=difficulty,
                    summary=str(parsed.get("summary") or description),
                    key_concepts=list(parsed.get("key_concepts") or subtopics),
                    hands_on_plan=list(parsed.get("hands_on_plan") or practice_tasks),
                    interview_questions=list(parsed.get("interview_questions") or []),
                    recommended_resources=resource_titles,
                )
        except Exception as exc:
            logger.warning("External AI provider call failed; falling back to structured guide: %s", exc)
            return None
