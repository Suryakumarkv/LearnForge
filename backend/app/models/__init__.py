"""SQLAlchemy model registry."""

from app.models.backend_roadmap import (
    BackendMilestone,
    BackendPlanConfig,
    BackendSkillProgress,
    DailyDeliverable,
)
from app.models.dsa import DSAAttempt, DSAProblem, DSAProblemSourceMapping
from app.models.github import GitHubAccount, GitHubCommit, GitHubEvent, GitHubRepository
from app.models.job_tracker import (
    ApplicationStatusHistory,
    Company,
    CompanyPrepResource,
    InterviewSchedule,
    JobApplication,
)
from app.models.notification import Notification, ReminderRule
from app.models.planner import DailyPlan, DailyTask, StudySession
from app.models.project import Project, ProjectMilestone, ProjectTask
from app.models.resource import LearningResource, UserNotes
from app.models.revision import RevisionSchedule
from app.models.roadmap import Module, Roadmap, RoadmapPhase, Subtopic, Topic
from app.models.user import User, UserPreferences

__all__ = [
    "User",
    "UserPreferences",
    "Roadmap",
    "RoadmapPhase",
    "Module",
    "Topic",
    "Subtopic",
    "LearningResource",
    "UserNotes",
    "DailyPlan",
    "DailyTask",
    "StudySession",
    "DSAProblem",
    "DSAProblemSourceMapping",
    "DSAAttempt",
    "RevisionSchedule",
    "Project",
    "ProjectMilestone",
    "ProjectTask",
    "GitHubAccount",
    "GitHubRepository",
    "GitHubEvent",
    "GitHubCommit",
    "Notification",
    "ReminderRule",
    "BackendPlanConfig",
    "BackendMilestone",
    "BackendSkillProgress",
    "DailyDeliverable",
    "Company",
    "JobApplication",
    "ApplicationStatusHistory",
    "InterviewSchedule",
    "CompanyPrepResource",
]
