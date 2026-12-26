"""Layer D (Data Access Layer) repository registry."""

from app.repositories.company_leetcode_repository import CompanyLeetCodeRepository
from app.repositories.dsa_repository import DSARepository
from app.repositories.job_tracker_repository import (
    ApplicationStatusHistoryRepository,
    CompanyRepository,
    InterviewRepository,
    JobApplicationRepository,
    PrepResourceRepository,
)
from app.repositories.progress_repository import ProgressRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.roadmap_repository import RoadmapRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository

__all__ = [
    "UserRepository",
    "DSARepository",
    "CompanyLeetCodeRepository",
    "RoadmapRepository",
    "ProjectRepository",
    "TaskRepository",
    "ProgressRepository",
    "CompanyRepository",
    "JobApplicationRepository",
    "ApplicationStatusHistoryRepository",
    "InterviewRepository",
    "PrepResourceRepository",
]
