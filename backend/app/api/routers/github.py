"""GitHub OAuth, repository tracking, webhook receiver, and activity API endpoints."""

import json
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Header, Query, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.github import (
    GitHubAccountResponse,
    GitHubActivityResponse,
    GitHubCallbackRequest,
    GitHubCommitResponse,
    GitHubConnectUrlResponse,
    GitHubLinkRequest,
    GitHubManualActivityRequest,
    GitHubRepositoryResponse,
    GitHubRepositoryUpdateRequest,
)
from app.services.github_service import GitHubService

router = APIRouter(prefix="/api/github", tags=["GitHub"])


@router.get("/connect/url", response_model=GitHubConnectUrlResponse)
def get_github_connect_url(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubConnectUrlResponse:
    """Get GitHub OAuth authorization URL or setup guidance."""
    return GitHubService(db).get_connect_url(current_user.id)


@router.post("/connect/callback", response_model=GitHubAccountResponse)
def complete_github_oauth(
    payload: GitHubCallbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubAccountResponse:
    """Exchange GitHub OAuth code server-side and persist encrypted token connection."""
    return GitHubService(db).handle_oauth_callback(
        current_user.id, payload.code, payload.state
    )


@router.delete("/connect", status_code=status.HTTP_204_NO_CONTENT)
def disconnect_github(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Disconnect GitHub account and remove stored OAuth token."""
    GitHubService(db).disconnect(current_user.id)


@router.get("/repositories", response_model=List[GitHubRepositoryResponse])
def list_repositories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[GitHubRepositoryResponse]:
    """List synced GitHub repositories."""
    return GitHubService(db).list_repositories(current_user.id)


@router.patch("/repositories/{repo_id}", response_model=GitHubRepositoryResponse)
def update_repository(
    repo_id: uuid.UUID,
    payload: GitHubRepositoryUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubRepositoryResponse:
    """Toggle repository tracking or link it to a LearnForge project."""
    return GitHubService(db).update_repository(current_user.id, repo_id, payload)


@router.post("/sync", response_model=GitHubActivityResponse)
def sync_github_activity(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubActivityResponse:
    """Manually trigger repository and push event sync via GitHub REST API."""
    return GitHubService(db).sync_account(current_user.id)


@router.get("/activity", response_model=GitHubActivityResponse)
def get_github_activity(
    days: int = Query(default=90, ge=7, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubActivityResponse:
    """Return GitHub contribution heatmap, weekly commit stats, push events, and commits."""
    return GitHubService(db).get_activity(current_user.id, days=days)


@router.post("/activity/record", response_model=GitHubCommitResponse, status_code=status.HTTP_201_CREATED)
def record_manual_activity(
    payload: GitHubManualActivityRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubCommitResponse:
    """Record a GitHub commit/push activity manually and link to a project or daily task."""
    return GitHubService(db).record_manual_activity(current_user.id, payload)


@router.patch("/commits/{commit_id}/link", response_model=GitHubCommitResponse)
def link_commit(
    commit_id: uuid.UUID,
    payload: GitHubLinkRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GitHubCommitResponse:
    """Link an existing GitHub commit to a project or daily learning task."""
    return GitHubService(db).link_commit(current_user.id, commit_id, payload)


@router.post("/webhook")
async def receive_github_webhook(
    request: Request,
    x_hub_signature_256: Optional[str] = Header(default=None),
    x_github_delivery: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    """Receive GitHub push webhook events securely with duplicate delivery protection."""
    raw = await request.body()
    payload = json.loads(raw.decode("utf-8"))
    return GitHubService(db).handle_webhook(
        x_hub_signature_256, raw, payload, delivery_id=x_github_delivery
    )
