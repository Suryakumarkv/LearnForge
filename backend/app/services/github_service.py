"""GitHub OAuth, REST API sync, HMAC webhook processing, and activity tracking."""

import hashlib
import hmac
import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import httpx
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.security import (
    create_access_token,
    decode_access_token,
    decrypt_secret,
    encrypt_secret,
)
from app.models.base import utcnow
from app.models.github import GitHubAccount, GitHubCommit, GitHubEvent, GitHubRepository
from app.schemas.github import (
    GitHubAccountResponse,
    GitHubActivityResponse,
    GitHubCommitResponse,
    GitHubConnectUrlResponse,
    GitHubEventResponse,
    GitHubLinkRequest,
    GitHubManualActivityRequest,
    GitHubRepositoryResponse,
    GitHubRepositoryUpdateRequest,
    HeatmapCell,
    WeeklyCommitPoint,
)
from app.services.time_utils import get_user_local_date

logger = get_logger(__name__)


class GitHubService:
    """Secure GitHub OAuth and repository/commit activity service."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def get_connect_url(self, user_id: uuid.UUID) -> GitHubConnectUrlResponse:
        if not self.settings.github_client_id or not self.settings.github_client_secret:
            return GitHubConnectUrlResponse(
                oauth_configured=False,
                authorize_url=None,
                redirect_uri=self.settings.github_redirect_uri,
                setup_instructions=(
                    "Set GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in your .env file with "
                    f"Authorization callback URL set to {self.settings.github_redirect_uri}."
                ),
            )

        state = create_access_token(
            subject=str(user_id),
            expires_delta=timedelta(minutes=15),
            extra_claims={"purpose": "github_oauth"},
        )
        params = urlencode(
            {
                "client_id": self.settings.github_client_id,
                "redirect_uri": self.settings.github_redirect_uri,
                "scope": "read:user repo",
                "state": state,
            }
        )
        return GitHubConnectUrlResponse(
            oauth_configured=True,
            authorize_url=f"https://github.com/login/oauth/authorize?{params}",
            redirect_uri=self.settings.github_redirect_uri,
        )

    def handle_oauth_callback(
        self, user_id: uuid.UUID, code: str, state: Optional[str] = None
    ) -> GitHubAccountResponse:
        if not self.settings.github_client_id or not self.settings.github_client_secret:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="GitHub OAuth is not configured on the server.",
            )
        if state:
            claims = decode_access_token(state)
            if (
                claims is None
                or claims.get("purpose") != "github_oauth"
                or claims.get("sub") != str(user_id)
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or expired GitHub OAuth state parameter.",
                )

        with httpx.Client(timeout=15.0) as client:
            token_res = client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": self.settings.github_client_id,
                    "client_secret": self.settings.github_client_secret,
                    "code": code,
                    "redirect_uri": self.settings.github_redirect_uri,
                },
            )
            token_res.raise_for_status()
            token_data = token_res.json()
            access_token = token_data.get("access_token")
            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=token_data.get("error_description") or "Failed to exchange GitHub OAuth code.",
                )

            gh_headers = {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json",
            }
            user_res = client.get("https://api.github.com/user", headers=gh_headers)
            user_res.raise_for_status()
            gh_user = user_res.json()

        encrypted_token = encrypt_secret(access_token)
        account = self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.user_id == user_id)
        )
        if account is None:
            account = GitHubAccount(
                user_id=user_id,
                github_user_id=str(gh_user["id"]),
                username=gh_user["login"],
                avatar_url=gh_user.get("avatar_url") or "",
                profile_url=gh_user.get("html_url") or "",
                access_token_encrypted=encrypted_token,
                scopes=token_data.get("scope", "read:user repo"),
                last_synced_at=utcnow(),
            )
            self.db.add(account)
        else:
            account.github_user_id = str(gh_user["id"])
            account.username = gh_user["login"]
            account.avatar_url = gh_user.get("avatar_url") or ""
            account.profile_url = gh_user.get("html_url") or ""
            account.access_token_encrypted = encrypted_token
            account.scopes = token_data.get("scope", "read:user repo")
            account.last_synced_at = utcnow()

        self.db.commit()
        self.db.refresh(account)
        self.sync_account(user_id)
        return GitHubAccountResponse.model_validate(account)

    def disconnect(self, user_id: uuid.UUID) -> None:
        account = self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.user_id == user_id)
        )
        if account is not None:
            self.db.delete(account)
            self.db.commit()

    def sync_account(self, user_id: uuid.UUID) -> GitHubActivityResponse:
        account = self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.user_id == user_id)
        )
        if account is None:
            raise HTTPException(status_code=404, detail="No GitHub account connected.")

        raw_token = decrypt_secret(account.access_token_encrypted)
        if raw_token:
            gh_headers = {
                "Authorization": f"Bearer {raw_token}",
                "Accept": "application/vnd.github+json",
            }
            with httpx.Client(timeout=15.0) as client:
                repos_res = client.get(
                    "https://api.github.com/user/repos?sort=pushed&per_page=50",
                    headers=gh_headers,
                )
                if repos_res.status_code == 401:
                    account.access_token_encrypted = ""
                    self.db.commit()
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="GitHub authorization expired or revoked. Please reconnect GitHub.",
                    )
                if repos_res.status_code in {403, 429} and repos_res.headers.get("X-RateLimit-Remaining") == "0":
                    reset_at = repos_res.headers.get("X-RateLimit-Reset", "soon")
                    logger.warning("GitHub API rate limit reached; reset=%s", reset_at)
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="GitHub API rate limit reached. Sync will retry automatically later.",
                    )
                if repos_res.status_code == 200:
                    self._upsert_repos(user_id, account.id, repos_res.json())

                events_res = client.get(
                    f"https://api.github.com/users/{account.username}/events?per_page=50",
                    headers=gh_headers,
                )
                if events_res.status_code in {403, 429} and events_res.headers.get("X-RateLimit-Remaining") == "0":
                    logger.warning("GitHub events rate limit reached for user_id=%s", user_id)
                elif events_res.status_code == 200:
                    self._ingest_events_api(user_id, events_res.json())

            account.last_synced_at = utcnow()
            self.db.commit()

        return self.get_activity(user_id)

    def _upsert_repos(
        self, user_id: uuid.UUID, account_id: uuid.UUID, repos_payload: List[Dict[str, Any]]
    ) -> None:
        existing = {
            r.full_name: r
            for r in self.db.scalars(
                select(GitHubRepository).where(GitHubRepository.account_id == account_id)
            )
        }
        for item in repos_payload:
            full_name = item["full_name"]
            pushed_at = (
                datetime.fromisoformat(item["pushed_at"].replace("Z", "+00:00"))
                if item.get("pushed_at")
                else None
            )
            repo = existing.get(full_name)
            if repo is None:
                self.db.add(
                    GitHubRepository(
                        account_id=account_id,
                        user_id=user_id,
                        github_repo_id=str(item["id"]),
                        name=item["name"],
                        full_name=full_name,
                        html_url=item["html_url"],
                        description=item.get("description") or "",
                        primary_language=item.get("language") or "",
                        is_private=bool(item.get("private", False)),
                        is_tracked=True,
                        last_pushed_at=pushed_at,
                    )
                )
            else:
                repo.description = item.get("description") or ""
                repo.primary_language = item.get("language") or ""
                repo.last_pushed_at = pushed_at

    def _ingest_events_api(
        self, user_id: uuid.UUID, events_payload: List[Dict[str, Any]]
    ) -> None:
        repos_by_name = {
            r.full_name: r
            for r in self.db.scalars(
                select(GitHubRepository).where(GitHubRepository.user_id == user_id)
            )
        }
        existing_events = set(
            self.db.scalars(
                select(GitHubEvent.external_event_id).where(GitHubEvent.user_id == user_id)
            )
        )
        existing_shas = set(
            self.db.scalars(
                select(GitHubCommit.sha).where(GitHubCommit.user_id == user_id)
            )
        )

        for ev in events_payload:
            if ev.get("type") != "PushEvent":
                continue
            ext_id = str(ev["id"])
            repo_name = ev.get("repo", {}).get("name", "")
            repo_obj = repos_by_name.get(repo_name)
            if repo_obj is not None and not repo_obj.is_tracked:
                continue

            occurred_at = datetime.fromisoformat(ev["created_at"].replace("Z", "+00:00"))
            commits = ev.get("payload", {}).get("commits", [])

            if ext_id not in existing_events:
                event_row = GitHubEvent(
                    user_id=user_id,
                    repository_id=repo_obj.id if repo_obj else None,
                    external_event_id=ext_id,
                    event_type="PushEvent",
                    repo_full_name=repo_name,
                    commit_count=max(1, len(commits)),
                    occurred_at=occurred_at,
                    linked_project_id=repo_obj.linked_project_id if repo_obj else None,
                )
                self.db.add(event_row)
                self.db.flush()
                existing_events.add(ext_id)
            else:
                event_row = None

            for c in commits:
                sha = c.get("sha")
                if not sha or sha in existing_shas:
                    continue
                self.db.add(
                    GitHubCommit(
                        user_id=user_id,
                        repository_id=repo_obj.id if repo_obj else None,
                        event_id=event_row.id if event_row else None,
                        sha=sha,
                        repo_full_name=repo_name,
                        message=c.get("message") or "",
                        commit_url=f"https://github.com/{repo_name}/commit/{sha}",
                        committed_at=occurred_at,
                        linked_project_id=repo_obj.linked_project_id if repo_obj else None,
                    )
                )
                existing_shas.add(sha)

    def handle_webhook(
        self,
        signature_header: Optional[str],
        raw_body: bytes,
        payload: Dict[str, Any],
        delivery_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Verify GitHub HMAC-SHA256 webhook signature, deduplicate retries, and record push."""
        secret = self.settings.github_webhook_secret
        if self.settings.is_production and not secret:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Webhook secret is not configured.",
            )
        if secret:
            if not signature_header or not signature_header.startswith("sha256="):
                raise HTTPException(status_code=401, detail="Missing webhook signature.")
            expected = "sha256=" + hmac.new(
                secret.encode("utf-8"), raw_body, hashlib.sha256
            ).hexdigest()
            if not hmac.compare_digest(expected, signature_header):
                raise HTTPException(status_code=401, detail="Invalid webhook signature.")

        sender_login = payload.get("sender", {}).get("login")
        if not sender_login:
            return {"status": "ignored", "reason": "No sender login"}

        account = self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.username == sender_login)
        )
        if account is None:
            return {"status": "ignored", "reason": "Unknown GitHub account"}

        ext_id = f"wh-{delivery_id or payload.get('after', uuid.uuid4().hex)}"
        existing_event = self.db.scalar(
            select(GitHubEvent.id).where(
                GitHubEvent.user_id == account.user_id,
                GitHubEvent.external_event_id == ext_id,
            )
        )
        if existing_event is not None:
            return {"status": "duplicate", "delivery_id": ext_id}

        repo_name = payload.get("repository", {}).get("full_name", "")
        commits = payload.get("commits", [])
        now = utcnow()
        ev = GitHubEvent(
            user_id=account.user_id,
            external_event_id=ext_id,
            event_type="PushEvent",
            repo_full_name=repo_name,
            commit_count=max(1, len(commits)),
            occurred_at=now,
        )
        self.db.add(ev)
        try:
            self.db.flush()
        except IntegrityError:
            self.db.rollback()
            return {"status": "duplicate", "delivery_id": ext_id}

        for c in commits:
            sha = c.get("id") or uuid.uuid4().hex
            exists = self.db.scalar(
                select(GitHubCommit.id).where(
                    GitHubCommit.user_id == account.user_id, GitHubCommit.sha == sha
                )
            )
            if exists is None:
                self.db.add(
                    GitHubCommit(
                        user_id=account.user_id,
                        event_id=ev.id,
                        sha=sha,
                        repo_full_name=repo_name,
                        message=c.get("message") or "",
                        commit_url=c.get("url") or "",
                        committed_at=now,
                    )
                )
        self.db.commit()
        return {"status": "recorded", "commits": len(commits), "delivery_id": ext_id}

    def list_repositories(self, user_id: uuid.UUID) -> List[GitHubRepositoryResponse]:
        rows = list(
            self.db.scalars(
                select(GitHubRepository)
                .where(GitHubRepository.user_id == user_id)
                .order_by(GitHubRepository.last_pushed_at.desc().nulls_last())
            )
        )
        return [GitHubRepositoryResponse.model_validate(r) for r in rows]

    def update_repository(
        self,
        user_id: uuid.UUID,
        repo_id: uuid.UUID,
        payload: GitHubRepositoryUpdateRequest,
    ) -> GitHubRepositoryResponse:
        repo = self.db.scalar(
            select(GitHubRepository).where(
                GitHubRepository.id == repo_id, GitHubRepository.user_id == user_id
            )
        )
        if repo is None:
            raise HTTPException(status_code=404, detail="Repository not found.")
        if payload.is_tracked is not None:
            repo.is_tracked = payload.is_tracked
        if payload.linked_project_id is not None:
            repo.linked_project_id = payload.linked_project_id
        self.db.commit()
        self.db.refresh(repo)
        return GitHubRepositoryResponse.model_validate(repo)

    def record_manual_activity(
        self, user_id: uuid.UUID, payload: GitHubManualActivityRequest
    ) -> GitHubCommitResponse:
        """Record a commit/push activity manually and link it to a project or daily task."""
        now = utcnow()
        sha = (payload.commit_sha or uuid.uuid4().hex)[:40]
        event = GitHubEvent(
            user_id=user_id,
            external_event_id=f"manual-{uuid.uuid4().hex}",
            event_type="PushEvent",
            repo_full_name=payload.repo_full_name.strip(),
            commit_count=1,
            occurred_at=now,
            linked_project_id=payload.linked_project_id,
            linked_daily_task_id=payload.linked_daily_task_id,
        )
        self.db.add(event)
        self.db.flush()

        commit = GitHubCommit(
            user_id=user_id,
            event_id=event.id,
            sha=sha,
            repo_full_name=payload.repo_full_name.strip(),
            message=payload.commit_message.strip(),
            commit_url=payload.commit_url.strip(),
            committed_at=now,
            linked_project_id=payload.linked_project_id,
            linked_daily_task_id=payload.linked_daily_task_id,
        )
        self.db.add(commit)
        self.db.commit()
        self.db.refresh(commit)
        return GitHubCommitResponse.model_validate(commit)

    def link_commit(
        self, user_id: uuid.UUID, commit_id: uuid.UUID, payload: GitHubLinkRequest
    ) -> GitHubCommitResponse:
        commit = self.db.scalar(
            select(GitHubCommit).where(
                GitHubCommit.id == commit_id, GitHubCommit.user_id == user_id
            )
        )
        if commit is None:
            raise HTTPException(status_code=404, detail="Commit not found.")
        if payload.linked_project_id is not None:
            commit.linked_project_id = payload.linked_project_id
        if payload.linked_daily_task_id is not None:
            commit.linked_daily_task_id = payload.linked_daily_task_id
        self.db.commit()
        self.db.refresh(commit)
        return GitHubCommitResponse.model_validate(commit)

    def get_activity(self, user_id: uuid.UUID, days: int = 90) -> GitHubActivityResponse:
        account = self.db.scalar(
            select(GitHubAccount).where(GitHubAccount.user_id == user_id)
        )
        tracked_repos_count = len(
            list(
                self.db.scalars(
                    select(GitHubRepository.id).where(
                        GitHubRepository.user_id == user_id,
                        GitHubRepository.is_tracked == True,  # noqa: E712
                    )
                )
            )
        )
        commits = list(
            self.db.scalars(
                select(GitHubCommit)
                .where(GitHubCommit.user_id == user_id)
                .order_by(GitHubCommit.committed_at.desc())
            )
        )
        events = list(
            self.db.scalars(
                select(GitHubEvent)
                .where(GitHubEvent.user_id == user_id)
                .order_by(GitHubEvent.occurred_at.desc())
            )
        )

        today = get_user_local_date(self.db, user_id)
        daily_counts: Dict[date, int] = defaultdict(int)
        for c in commits:
            dt = c.committed_at
            d = dt.date() if isinstance(dt, datetime) else today
            daily_counts[d] += 1

        heatmap = [
            HeatmapCell(
                date=today - timedelta(days=offset),
                count=daily_counts.get(today - timedelta(days=offset), 0),
            )
            for offset in range(days - 1, -1, -1)
        ]

        # Weekly stats (last 8 weeks)
        weekly_commits: Dict[date, int] = defaultdict(int)
        weekly_events: Dict[date, int] = defaultdict(int)
        for c in commits:
            d = c.committed_at.date()
            wk = d - timedelta(days=d.weekday())
            weekly_commits[wk] += 1
        for e in events:
            d = e.occurred_at.date()
            wk = d - timedelta(days=d.weekday())
            weekly_events[wk] += 1

        current_week = today - timedelta(days=today.weekday())
        weekly_stats = [
            WeeklyCommitPoint(
                week_start=current_week - timedelta(weeks=w),
                commits=weekly_commits.get(current_week - timedelta(weeks=w), 0),
                push_events=weekly_events.get(current_week - timedelta(weeks=w), 0),
            )
            for w in range(7, -1, -1)
        ]

        commits_today = daily_counts.get(today, 0)
        last_push_at = events[0].occurred_at if events else (commits[0].committed_at if commits else None)

        return GitHubActivityResponse(
            connected=account is not None,
            account=GitHubAccountResponse.model_validate(account) if account else None,
            oauth_configured=bool(
                self.settings.github_client_id and self.settings.github_client_secret
            ),
            total_commits=len(commits),
            commits_today=commits_today,
            push_events_count=len(events),
            tracked_repos_count=tracked_repos_count,
            pushed_today=commits_today > 0,
            last_push_at=last_push_at,
            heatmap=heatmap,
            weekly_stats=weekly_stats,
            recent_events=[GitHubEventResponse.model_validate(e) for e in events[:20]],
            recent_commits=[GitHubCommitResponse.model_validate(c) for c in commits[:25]],
        )
