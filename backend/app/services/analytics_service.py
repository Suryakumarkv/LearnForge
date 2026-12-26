"""Business Logic Layer: Analytics Service delegating persistence to ProgressRepository & RoadmapRepository with optional Redis caching."""

import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from typing import Dict, Set

from sqlalchemy.orm import Session

from app.core.redis_client import cache
from app.repositories.progress_repository import ProgressRepository
from app.repositories.roadmap_repository import RoadmapRepository
from app.schemas.projects_analytics import (
    AnalyticsResponse,
    DashboardStatsResponse,
    HeatmapDay,
    MonthlyActivityPoint,
    PhaseCompletionItem,
    TopicStrengthItem,
    WeeklyDSAPoint,
    WeeklyHourPoint,
)
from app.seeds.seed_runner import seed_user_workspace
from app.services.time_utils import (
    get_user_local_date,
    get_user_timezone_name,
    utc_to_user_local_date,
)

SOLVED_STATUSES = {"Solved", "Re-solved", "Mastered"}


class AnalyticsService:
    """Computes genuine progress, streak, consistency, and trend charts from persisted tables."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.progress_repo = ProgressRepository(db)
        self.roadmap_repo = RoadmapRepository(db)

    def _ensure_seeded(self, user_id: uuid.UUID) -> None:
        if self.roadmap_repo.count_roadmaps(user_id) == 0:
            seed_user_workspace(self.db, user_id)

    def get_dashboard_stats(self, user_id: uuid.UUID) -> DashboardStatsResponse:
        cache_key = f"dash_stats:{user_id}"
        cached = cache.get_json(cache_key)
        if isinstance(cached, dict):
            return DashboardStatsResponse.model_validate(cached)

        self._ensure_seeded(user_id)

        topics = self.progress_repo.list_domain_topics(user_id, "ai-engineering")
        total_topics = len(topics)
        completed_topics = sum(1 for t in topics if t.status == "Completed")
        ai_pct = round((completed_topics / total_topics) * 100, 1) if total_topics > 0 else 0.0

        problems = self.progress_repo.list_dsa_problems(user_id)
        total_dsa = len(problems)
        solved_dsa = sum(1 for p in problems if p.status in SOLVED_STATUSES)
        dsa_pct = round((solved_dsa / total_dsa) * 100, 1) if total_dsa > 0 else 0.0

        projects = self.progress_repo.list_projects(user_id)
        total_projects = len(projects)
        completed_projects = sum(1 for p in projects if p.status == "Completed")
        proj_pct = (
            round((completed_projects / total_projects) * 100, 1)
            if total_projects > 0
            else 0.0
        )

        overall = round(ai_pct * 0.5 + dsa_pct * 0.35 + proj_pct * 0.15, 1)

        sessions = self.progress_repo.list_completed_study_sessions(user_id)
        session_minutes = sum(s.duration_minutes for s in sessions)
        topic_minutes = sum(t.actual_minutes_spent for t in topics)
        total_hours = round(max(session_minutes, topic_minutes) / 60.0, 1)

        tz_name = get_user_timezone_name(self.db, user_id)
        commits = self.progress_repo.list_github_commits(user_id)
        today = get_user_local_date(self.db, user_id)
        pushed_today = any(
            utc_to_user_local_date(c.committed_at, tz_name) == today for c in commits
        )

        streak = self._compute_streak(user_id, today, tz_name)

        dto = DashboardStatsResponse(
            overall_progress=overall,
            ai_engineering_progress=ai_pct,
            java_dsa_progress=dsa_pct,
            problems_solved=solved_dsa,
            problems_remaining=total_dsa - solved_dsa,
            total_study_hours=total_hours,
            current_streak_days=streak,
            github_contributions=len(commits),
            github_pushed_today=pushed_today,
            projects_completed=completed_projects,
            total_projects=total_projects,
        )
        cache.set_json(cache_key, dto.model_dump(), ttl_seconds=60)
        return dto

    def get_analytics(self, user_id: uuid.UUID, range_days: int = 90) -> AnalyticsResponse:
        dash = self.get_dashboard_stats(user_id)
        tz_name = get_user_timezone_name(self.db, user_id)
        today = get_user_local_date(self.db, user_id)
        cutoff = today - timedelta(days=range_days - 1)
        cutoff_dt = datetime.combine(cutoff, datetime.min.time(), tzinfo=timezone.utc)

        sessions = self.progress_repo.list_completed_study_sessions(user_id, since=cutoff_dt)
        attempts = self.progress_repo.list_dsa_attempts(user_id, since=cutoff_dt)
        commits = self.progress_repo.list_github_commits(user_id, since=cutoff_dt)
        events = self.progress_repo.list_github_events(user_id, since=cutoff_dt)
        problems = self.progress_repo.list_dsa_problems(user_id)

        week_start = today - timedelta(days=6)
        month_start = today - timedelta(days=29)
        weekly_mins = sum(
            s.duration_minutes
            for s in sessions
            if utc_to_user_local_date(s.started_at, tz_name) >= week_start
        )
        monthly_mins = sum(
            s.duration_minutes
            for s in sessions
            if utc_to_user_local_date(s.started_at, tz_name) >= month_start
        )

        dist_mins: Dict[str, int] = defaultdict(int)
        for s in sessions:
            dist_mins[s.category] += s.duration_minutes
        study_distribution = [
            {"name": "AI Engineering", "minutes": dist_mins.get("ai", 0)},
            {"name": "Java DSA", "minutes": dist_mins.get("dsa", 0)},
            {"name": "Projects", "minutes": dist_mins.get("project", 0)},
            {"name": "Revision", "minutes": dist_mins.get("revision", 0)},
        ]

        num_weeks = max(2, min(12, range_days // 7))
        cur_wk = today - timedelta(days=today.weekday())
        wk_cat: Dict[date, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for s in sessions:
            d = utc_to_user_local_date(s.started_at, tz_name)
            wk = d - timedelta(days=d.weekday())
            wk_cat[wk][s.category] += s.duration_minutes

        weekly_study_hours = []
        for w in range(num_weeks - 1, -1, -1):
            wk_d = cur_wk - timedelta(weeks=w)
            ai_h = round(wk_cat[wk_d].get("ai", 0) / 60.0, 2)
            dsa_h = round(wk_cat[wk_d].get("dsa", 0) / 60.0, 2)
            proj_h = round(
                (wk_cat[wk_d].get("project", 0) + wk_cat[wk_d].get("revision", 0)) / 60.0,
                2,
            )
            weekly_study_hours.append(
                WeeklyHourPoint(
                    week_start=wk_d.isoformat(),
                    ai_hours=ai_h,
                    dsa_hours=dsa_h,
                    project_hours=proj_h,
                    total_hours=round(ai_h + dsa_h + proj_h, 2),
                )
            )

        m_mins: Dict[str, int] = defaultdict(int)
        m_solved: Dict[str, int] = defaultdict(int)
        m_commits: Dict[str, int] = defaultdict(int)
        for s in sessions:
            m_mins[utc_to_user_local_date(s.started_at, tz_name).strftime("%Y-%m")] += s.duration_minutes
        for a in attempts:
            if a.outcome in {"Solved", "Re-solved"}:
                m_solved[utc_to_user_local_date(a.created_at, tz_name).strftime("%Y-%m")] += 1
        for c in commits:
            m_commits[utc_to_user_local_date(c.committed_at, tz_name).strftime("%Y-%m")] += 1

        months_ordered = []
        for i in range(5, -1, -1):
            ref = today.replace(day=1) - timedelta(days=i * 28)
            ym = ref.strftime("%Y-%m")
            if ym not in months_ordered:
                months_ordered.append(ym)
        monthly_activity = [
            MonthlyActivityPoint(
                month=ym,
                study_hours=round(m_mins.get(ym, 0) / 60.0, 1),
                problems_solved=m_solved.get(ym, 0),
                commits=m_commits.get(ym, 0),
            )
            for ym in months_ordered
        ]

        wk_dsa: Dict[date, int] = defaultdict(int)
        for a in attempts:
            if a.outcome in {"Solved", "Re-solved"}:
                d = utc_to_user_local_date(a.created_at, tz_name)
                wk_dsa[d - timedelta(days=d.weekday())] += 1
        dsa_weekly_trend = [
            WeeklyDSAPoint(
                week_start=(cur_wk - timedelta(weeks=w)).isoformat(),
                solved=wk_dsa.get(cur_wk - timedelta(weeks=w), 0),
            )
            for w in range(num_weeks - 1, -1, -1)
        ]

        day_mins: Dict[date, int] = defaultdict(int)
        day_probs: Dict[date, int] = defaultdict(int)
        day_commits: Dict[date, int] = defaultdict(int)
        for s in sessions:
            day_mins[utc_to_user_local_date(s.started_at, tz_name)] += s.duration_minutes
        for a in attempts:
            if a.outcome in {"Solved", "Re-solved"}:
                day_probs[utc_to_user_local_date(a.created_at, tz_name)] += 1
        for c in commits:
            day_commits[utc_to_user_local_date(c.committed_at, tz_name)] += 1

        activity_heatmap = []
        active_days = 0
        for offset in range(range_days - 1, -1, -1):
            d = today - timedelta(days=offset)
            sm = day_mins.get(d, 0)
            ps = day_probs.get(d, 0)
            cm = day_commits.get(d, 0)
            score = (1 if sm > 0 else 0) + ps + cm
            if score > 0:
                active_days += 1
            activity_heatmap.append(
                HeatmapDay(
                    date=d.isoformat(),
                    activity_score=score,
                    study_minutes=sm,
                    problems_solved=ps,
                    commits=cm,
                )
            )

        consistency_score = round((active_days / max(1, range_days)) * 100, 1)

        phases = self.progress_repo.list_phases_with_topics(user_id, "ai-engineering")
        roadmap_completion = []
        for ph in phases:
            ph_topics = ph.topics
            ph_done = sum(1 for t in ph_topics if t.status == "Completed")
            ph_total = len(ph_topics)
            roadmap_completion.append(
                PhaseCompletionItem(
                    phase_number=ph.phase_number,
                    title=ph.title,
                    completed=ph_done,
                    total=ph_total,
                    percentage=round((ph_done / ph_total) * 100, 1)
                    if ph_total > 0
                    else 0.0,
                )
            )

        t_tot: Dict[str, int] = defaultdict(int)
        t_sol: Dict[str, int] = defaultdict(int)
        for p in problems:
            t_tot[p.topic] += 1
            if p.status in SOLVED_STATUSES:
                t_sol[p.topic] += 1
        topic_strengths = [
            TopicStrengthItem(
                topic=topic,
                solved=t_sol[topic],
                total=tot,
                percentage=round((t_sol[topic] / tot) * 100, 1) if tot > 0 else 0.0,
            )
            for topic, tot in sorted(t_tot.items())
        ]

        revs = self.progress_repo.list_revisions(user_id)
        tot_rev = sum(r.review_count for r in revs)
        succ_rev = sum(r.success_count for r in revs)
        rev_rate = round((succ_rev / tot_rev) * 100, 1) if tot_rev > 0 else 0.0

        return AnalyticsResponse(
            range_days=range_days,
            total_learning_hours=dash.total_study_hours,
            weekly_learning_hours=round(weekly_mins / 60.0, 1),
            monthly_learning_hours=round(monthly_mins / 60.0, 1),
            ai_completion_percentage=dash.ai_engineering_progress,
            dsa_completion_percentage=dash.java_dsa_progress,
            problems_solved=dash.problems_solved,
            easy_solved=sum(
                1 for p in problems if p.difficulty == "Easy" and p.status in SOLVED_STATUSES
            ),
            medium_solved=sum(
                1 for p in problems if p.difficulty == "Medium" and p.status in SOLVED_STATUSES
            ),
            hard_solved=sum(
                1 for p in problems if p.difficulty == "Hard" and p.status in SOLVED_STATUSES
            ),
            github_commits=len(commits),
            github_push_events=len(events),
            projects_completed=dash.projects_completed,
            revision_success_rate=rev_rate,
            daily_streak=dash.current_streak_days,
            consistency_score=consistency_score,
            study_distribution=study_distribution,
            weekly_study_hours=weekly_study_hours,
            monthly_activity=monthly_activity,
            dsa_weekly_trend=dsa_weekly_trend,
            activity_heatmap=activity_heatmap,
            roadmap_completion=roadmap_completion,
            topic_strengths=topic_strengths,
        )

    def _compute_streak(
        self, user_id: uuid.UUID, today: date, tz_name: str = "Asia/Kolkata"
    ) -> int:
        active_dates: Set[date] = set()
        for s in self.progress_repo.list_completed_study_sessions(user_id):
            active_dates.add(utc_to_user_local_date(s.started_at, tz_name))
        for a in self.progress_repo.list_dsa_attempts(user_id):
            active_dates.add(utc_to_user_local_date(a.created_at, tz_name))
        for t in self.progress_repo.list_completed_daily_tasks(user_id):
            if t.completed_at:
                active_dates.add(utc_to_user_local_date(t.completed_at, tz_name))
        for c in self.progress_repo.list_github_commits(user_id):
            active_dates.add(utc_to_user_local_date(c.committed_at, tz_name))

        streak = 0
        cursor = today
        if cursor not in active_dates and (today - timedelta(days=1)) in active_dates:
            cursor = today - timedelta(days=1)
        while cursor in active_dates:
            streak += 1
            cursor -= timedelta(days=1)
        return streak
