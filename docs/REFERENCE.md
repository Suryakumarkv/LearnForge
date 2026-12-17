# LearnForge — Complete Technical & Modification Reference

> **Purpose:** Single source of truth for understanding, running, and modifying every layer of **LearnForge** (Next.js 16 frontend, FastAPI backend, SQLAlchemy/Alembic database, Redis/Celery background jobs, curriculum/DSA seeders, and GitHub integration).

---

## 1. System Architecture

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ Next.js 16 Frontend (http://localhost:3000)                             │
│ App Router · React 19 · TypeScript (strict) · Tailwind CSS v4 · Radix   │
│ TanStack Query v5 · Zustand (learnforge_token / learnforge_theme)       │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │ HTTP / JSON (Bearer JWT via apiFetch)
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ FastAPI Backend (http://localhost:8000 · Swagger: /docs)                │
│ Pydantic v2 · SQLAlchemy 2.0 · PyJWT + bcrypt · CORS + X-Request-ID     │
└───────────────┬───────────────────────────────────┬─────────────────────┘
                │                                   │
                ▼                                   ▼
┌───────────────────────────────┐   ┌─────────────────────────────────────┐
│ PostgreSQL 16 / SQLite DB     │   │ Redis 7 + Celery Worker / Beat      │
│ Alembic Migrations (UUID PKs) │   │ Caching (in-memory fallback)        │
└───────────────────────────────┘   │ Scheduled reminders & GitHub sync   │
                                    └─────────────────────────────────────┘
```

### Runtime Modes
| Component | Local Dev (Windows) | Production (`docker-compose.yml`) |
| :--- | :--- | :--- |
| **Database** | SQLite (`sqlite:///./learnforge.db`) fallback or PostgreSQL | `postgres:16-alpine` on `:5432` |
| **Cache & Broker** | In-memory cache fallback if Redis is not running | `redis:7-alpine` on `:6379` |
| **Backend** | `uvicorn app.main:app --port 8000` | `alembic upgrade head && uvicorn ... --port 8000` |
| **Workers** | Optional Celery worker + Beat | `celery-worker` & `celery-beat` services |
| **Frontend** | `next dev --webpack` or `next build --webpack && next start -p 3000` | Next.js production container on `:3000` |

---

## 2. Repository Layout

### Root Files
| Path | Responsibility |
| :--- | :--- |
| `.env.example` | Template for app secrets, DB URL, Redis/Celery URLs, GitHub OAuth, and `NEXT_PUBLIC_API_URL` |
| `docker-compose.yml` | Multi-service stack (`postgres`, `redis`, `backend`, `celery-worker`, `celery-beat`, `frontend`) |
| `.github/workflows/ci.yml` | GitHub Actions CI: `alembic upgrade head` + `pytest -v`, and `tsc --noEmit` + `eslint` + `npm run build` |
| `.git/hooks/post-commit` | Local Git hook that pushes commits to `origin <branch>` automatically |
| `README.md` | Quickstart instructions and OAuth overview |
| `docs/REFERENCE.md` | This comprehensive architecture and change guide |

### Backend (`backend/`)
| Path | Responsibility |
| :--- | :--- |
| `backend/app/main.py` | FastAPI initialization, `lifespan` (`Base.metadata.create_all`), CORS, `X-Request-ID` middleware, global 500 handler, `/api/health`, router registration |
| `backend/app/core/config.py` | `Settings` (`pydantic_settings.BaseSettings`) loaded from `.env` |
| `backend/app/core/database.py` | SQLAlchemy 2.0 `engine`, `SessionLocal`, `Base`, `get_db`, SQLite `PRAGMA foreign_keys=ON` hook |
| `backend/app/core/security.py` | `hash_password` / `verify_password` (`bcrypt`), `create_access_token` / `decode_access_token` (`PyJWT`, `HS256`) |
| `backend/app/core/logging.py` | Structured application logger setup |
| `backend/app/core/redis_client.py` | `CacheService` using Redis with automatic in-memory TTL fallback |
| `backend/app/core/celery_app.py` | Celery app and Beat cron schedule (`Asia/Kolkata` timezone) |
| `backend/app/tasks/scheduled.py` | Celery Beat tasks: `dispatch_due_reminders`, `sync_all_github_accounts`, `generate_weekly_summaries` |
| `backend/app/api/deps.py` | `get_current_user` Bearer JWT dependency |
| `backend/app/api/routers/*.py` | HTTP route handlers (15 router files across all features) |
| `backend/app/models/*.py` | SQLAlchemy 2.0 declarative models (19 tables with UUID PKs and UTC timestamps) |
| `backend/app/schemas/*.py` | Pydantic v2 request/response schemas |
| `backend/app/repositories/user_repository.py` | User lookup and creation persistence helpers |
| `backend/app/services/*.py` | Business logic layer (`auth`, `roadmap`, `dsa`, `planner`, `revision`, `notification`, `github`, `project`, `analytics`, `settings`) |
| `backend/app/seeds/*.py` | Idempotent seeders for 12 roadmaps, curated resources, unified DSA sheets, and 7 capstone projects |
| `backend/alembic/` | Database migration config (`env.py`) and versioned migration scripts |
| `backend/tests/` | Pytest integration/unit suite (6 test modules + `conftest.py`) |

### Frontend (`frontend/`)
| Path | Responsibility |
| :--- | :--- |
| `frontend/next.config.ts` | Next.js configuration |
| `frontend/postcss.config.mjs` | PostCSS pipeline configured with `@tailwindcss/postcss` |
| `frontend/src/app/layout.tsx` | Root HTML shell (`dark` class default), metadata, wraps app in `Providers` |
| `frontend/src/app/globals.css` | CSS variables (`:root` light theme, `.dark` obsidian/ember theme), Inter & JetBrains Mono fonts, `.tabular-nums`, scrollbar styling |
| `frontend/src/app/icon.svg` | Custom LearnForge SVG favicon (dark tile + orange spark + anvil) |
| `frontend/src/app/*/page.tsx` | App Router pages (17 routes total) |
| `frontend/src/components/providers.tsx` | `QueryClientProvider` (`staleTime: 30s`, `retry: 1`) and `useUIStore.hydrate()` |
| `frontend/src/components/layout/app-shell.tsx` | Collapsible desktop sidebar (`NAV_GROUPS`), mobile drawer, header notifications popover, active timer badge, `Ctrl/Cmd+K` command palette, auth guard |
| `frontend/src/components/dsa/` | `problem-row.tsx` (compact problem list row) and `solve-dialog.tsx` (mark solved, language, complexity, notes dialog) |
| `frontend/src/components/ui/` | Reusable UI primitives (`brand-logo.tsx`, `domain-icon.tsx`, `button.tsx`, `card.tsx`, `badge.tsx`, `dialog.tsx`, `input.tsx`, `progress.tsx`, `stat-card.tsx`, `tabs.tsx`) |
| `frontend/src/lib/api.ts` | `API_BASE_URL`, `apiFetch<T>()` Bearer wrapper, `ApiError`, and core TypeScript auth interfaces |
| `frontend/src/lib/types.ts` | Full domain TypeScript interfaces (`Roadmap`, `Topic`, `DSAProblem`, `DailyPlan`, `Project`, `AnalyticsResponse`, etc.) |
| `frontend/src/stores/ui-store.ts` | Zustand store (`theme`, `sidebarCollapsed`, `mobileNavOpen`, `token`, `user`, `hydrated`) |

---

## 3. Environment Variables & Infrastructure

### Environment Variables (`backend/app/core/config.py` & `.env.example`)
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `APP_NAME` | `LearnForge` | Display name in API metadata & `/api/health` |
| `ENVIRONMENT` | `development` | `development` / `production` tag |
| `DEBUG` | `true` | Controls logging verbosity |
| `SECRET_KEY` | dev fallback string | JWT signing key (`HS256`) and GitHub OAuth `state` token secret — **must override in production** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `10080` (7 days) | JWT lifetime |
| `FRONTEND_URL` | `http://localhost:3000` | Frontend base URL |
| `BACKEND_CORS_ORIGINS` | `["http://localhost:3000","http://127.0.0.1:3000"]` | Accepted as JSON array string or comma-separated string |
| `DATABASE_URL` | `sqlite:///./learnforge.db` | SQLAlchemy connection URI (`postgresql+psycopg://...` in Docker Compose) |
| `REDIS_URL` | `redis://localhost:6379/0` | Cache connection |
| `CELERY_BROKER_URL` | `redis://localhost:6379/1` | Celery task queue |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/2` | Celery results DB |
| `GITHUB_CLIENT_ID` | `""` | GitHub OAuth App client ID |
| `GITHUB_CLIENT_SECRET` | `""` | GitHub OAuth App secret |
| `GITHUB_REDIRECT_URI` | `http://localhost:3000/settings/github/callback` | Must match GitHub OAuth App callback URL |
| `GITHUB_WEBHOOK_SECRET` | `""` | HMAC-SHA256 secret verifying `POST /api/github/webhook` |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Frontend `apiFetch` base URL |
| `NEXT_PUBLIC_APP_NAME` | `LearnForge` | Frontend app name env var |

### Docker Compose Services (`docker-compose.yml`)
- `postgres` (`postgres:16-alpine`, port `5432`, volume `postgres_data`)
- `redis` (`redis:7-alpine`, port `6379`, volume `redis_data`)
- `backend` (port `8000`, runs `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000`)
- `celery-worker` (`celery -A app.core.celery_app:celery_app worker --loglevel=info`)
- `celery-beat` (`celery -A app.core.celery_app:celery_app beat --loglevel=info`)
- `frontend` (port `3000`, `NEXT_PUBLIC_API_URL=http://localhost:8000`)

---

## 4. Database Schema & Migrations

All models inherit `UUIDPrimaryKeyMixin` (UUID v4 primary keys) and `TimestampMixin` (`created_at`, `updated_at` UTC timestamps) from `backend/app/models/base.py`.

### Tables Overview (19 Models across 9 files)
| File | Models / Tables | Key Columns & Constraints |
| :--- | :--- | :--- |
| `user.py` | `User` (`users`), `UserPreferences` (`user_preferences`) | `email` (unique), `onboarding_completed`, `demo_mode`; `UserPreferences` (`user_id` unique FK) holds `active_domain_slug` (default `"ai-engineering"`), daily minutes (`180` = `90` AI + `60` DSA + `30` project), `skill_levels` JSON, `preferred_study_slots` JSON, `timezone` (`"Asia/Kolkata"`), `theme_mode` (`"dark"`) |
| `roadmap.py` | `Roadmap` (`roadmaps`), `RoadmapPhase` (`roadmap_phases`), `Module` (`modules`), `Topic` (`topics`), `Subtopic` (`subtopics`) | Hierarchy: `Roadmap` (`domain_slug`, `target_role`, `duration_months`) → `RoadmapPhase` (`phase_number`, `project_assignment`) → `Module` → `Topic` (`status` default `"Not Started"`, `estimated_minutes`, `actual_minutes_spent`, `prerequisites` JSON, `practice_tasks` JSON, `revision_status`, `completed_at`) → `Subtopic` (`is_completed`) |
| `resource.py` | `LearningResource` (`learning_resources`), `UserNotes` (`user_notes`) | `LearningResource` links optionally to `phase_id` and `topic_id`, tracks `platform`, `resource_type`, `url_verified`, `completion_status`, `personal_rating`, `is_bookmarked`; `UserNotes` stores polymorphic `entity_type` + `entity_id` notes |
| `dsa.py` | `DSAProblem` (`dsa_problems`), `DSAProblemSourceMapping` (`dsa_problem_source_mappings`), `DSAAttempt` (`dsa_attempts`) | `DSAProblem` has `UniqueConstraint("user_id", "canonical_slug")`, `leetcode_number`, `leetcode_url`, `needs_url_verification`, `difficulty`, `topic`, `youtube_url`, `status`, `preferred_language` (`"Java"`), `attempt_count`, `confidence_score`; `DSAProblemSourceMapping` has `UniqueConstraint("problem_id", "source_sheet")` mapping to `striver_a2z` / `neetcode_150` |
| `planner.py` | `DailyPlan` (`daily_plans`), `DailyTask` (`daily_tasks`), `StudySession` (`study_sessions`) | `DailyPlan` has `UniqueConstraint("user_id", "plan_date")`; `DailyTask` tracks `category` (`ai`, `ai_practice`, `dsa`, `project`, `revision`, `checklist`), `rolled_over_from`, and optional FKs to `topics`, `dsa_problems`, `project_tasks`; `StudySession` tracks active/completed timer durations |
| `revision.py` | `RevisionSchedule` (`revision_schedules`) | Links `topic_id` or `dsa_problem_id`, `stage_index` (`0..4`), `interval_days` (`1, 3, 7, 14, 30`), `due_date`, `last_rating` (`Pending`, `Easy`, `Moderate`, `Difficult`), `status` (`Due`, `Upcoming`, `Mastered`, `Weak`) |
| `project.py` | `Project` (`projects`), `ProjectMilestone` (`project_milestones`), `ProjectTask` (`project_tasks`) | `Project` includes `domain_slug`, optional `phase_id`, `tech_stack` JSON, `github_repo_url`, `demo_url`, `documentation`, `status` (`Backlog`, `To Do`, `In Progress`, `Testing`, `Completed`) |
| `github.py` | `GitHubAccount` (`github_accounts`), `GitHubRepository` (`github_repositories`), `GitHubEvent` (`github_events`), `GitHubCommit` (`github_commits`) | `GitHubAccount.access_token_encrypted` stays server-side only; uniqueness enforced per user/account (`uq_github_repo_account_name`, `uq_github_event_user_ext`, `uq_github_commit_user_sha`); events/commits support optional linking to `projects` and `daily_tasks` |
| `notification.py` | `Notification` (`notifications`), `ReminderRule` (`reminder_rules`) | `Notification` handles read state, `snoozed_until`, `action_url`; `ReminderRule` schedules `HH:MM` triggers per `days_of_week` with `browser_push_enabled` and `in_app_enabled` |

### Existing Alembic Migrations (`backend/alembic/versions/`)
1. `11901ae8e5b8_initial_schema.py` — Base tables across all modules.
2. `27c9b6e78559_add_roadmap_domain_fields.py` — Multi-domain `domain_slug` and `target_role` fields on `roadmaps`.
3. `098fcf10833f_add_active_domain_to_prefs_and_projects.py` — `active_domain_slug` on `user_preferences` and `domain_slug` on `projects`.

---

## 5. FastAPI API Reference

All routes except `/api/health`, `/api/auth/register`, `/api/auth/login`, `/api/auth/guest`, and `/api/github/webhook` require `Authorization: Bearer <jwt>`.

| Prefix / Router | Endpoints | Purpose |
| :--- | :--- | :--- |
| **Health** (`main.py`) | `GET /api/health` | Service status check |
| **Auth** (`auth.py`) | `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/guest`, `GET /api/auth/me` | Register/login return JWT + seeded workspace; `/guest` creates isolated seeded workspace (`onboarding_completed=True`) |
| **Roadmaps** (`roadmaps.py`) | `GET /api/roadmaps/domains`, `GET /api/roadmaps` | List all 12 domain summaries; get full hierarchy (`Roadmap → Phase → Module → Topic → Subtopic`) for `?domain=` |
| **Phases** (`phases.py`) | `GET /api/phases`, `GET /api/phases/{phase_id}` | List phase summaries and phase details |
| **Topics** (`topics.py`) | `PATCH /api/topics/{topic_id}`, `PATCH /api/topics/subtopics/{subtopic_id}` | Update topic status/notes/minutesSpent/revisionStatus, toggle subtopic completion |
| **Resources** (`resources.py`) | `GET /api/resources`, `POST /api/resources`, `PATCH /api/resources/{resource_id}`, `DELETE /api/resources/{resource_id}` | Filterable library (`domain_slug`, platform, type, search, bookmarked), URL validation, bookmarks & ratings |
| **DSA** (`dsa.py`) | `GET /api/dsa/problems`, `GET /api/dsa/stats`, `GET /api/dsa/random`, `GET /api/dsa/mock-interview`, `GET /api/dsa/attempts`, `GET /api/dsa/problems/{id}`, `POST /api/dsa/problems/{id}/solve`, `PATCH /api/dsa/problems/{id}`, `POST /api/dsa/import` | Unified problem explorer (`striver_a2z` / `neetcode_150` sheet filter, topic, difficulty, status), solve logging, mock interview generator, idempotent import |
| **Daily Plans** (`daily_plans.py`) | `GET /api/daily-plans/today`, `POST /api/daily-plans/rollover`, `POST /api/daily-plans/tasks`, `PATCH /api/daily-plans/tasks/{task_id}` | Generates today's adaptive mission (respecting `active_domain_slug` or `?domain=`), rolls over incomplete tasks, manages daily checklist/tasks |
| **Study Sessions** (`study_sessions.py`) | `GET /api/study-sessions`, `GET /api/study-sessions/active`, `POST /api/study-sessions/start`, `POST /api/study-sessions/{id}/stop` | Live study timer backed by persisted `StudySession` rows |
| **Revisions** (`revisions.py`) | `GET /api/revisions`, `GET /api/dsa/revisions`, `POST /api/revisions/{id}/review`, `POST /api/dsa/revisions/{id}/review` | Spaced repetition queues (`due_today`, `overdue`, `upcoming`, `mastered`, `weak`) and `Easy` / `Moderate` / `Difficult` review grading |
| **GitHub** (`github.py`) | `GET /api/github/connect/url`, `POST /api/github/connect/callback`, `DELETE /api/github/connect`, `GET /api/github/repositories`, `PATCH /api/github/repositories/{id}`, `POST /api/github/sync`, `GET /api/github/activity`, `POST /api/github/activity/record`, `PATCH /api/github/commits/{id}/link`, `POST /api/github/webhook` | GitHub OAuth flow, repo tracking toggle, REST API sync, heatmap & weekly stats, commit-to-project/task linking, HMAC webhook |
| **Projects** (`projects.py`) | `GET /api/projects`, `POST /api/projects`, `PATCH /api/projects/{id}`, `POST /api/projects/{id}/tasks`, `PATCH /api/projects/tasks/{id}`, `POST /api/projects/{id}/milestones`, `PATCH /api/projects/milestones/{id}` | Kanban portfolio projects, milestones, and tasks (`domain_slug` filterable) |
| **Dashboard & Analytics** (`dashboard.py`, `analytics.py`) | `GET /api/dashboard`, `GET /api/analytics` | Database-derived KPIs, streak, heatmaps, study hours, DSA trends, topic strengths (`?range_days=90`) |
| **Notifications** (`notifications.py`) | `GET /api/notifications`, `POST /api/notifications/evaluate-reminders`, `POST /api/notifications/read-all`, `PATCH /api/notifications/{id}/read`, `PATCH /api/notifications/{id}/snooze`, `GET/POST/PATCH/DELETE /api/notifications/rules` | In-app notifications, browser-push trigger evaluation, snooze, CRUD on recurring `ReminderRule` schedules |
| **Settings** (`settings.py`) | `GET /api/settings`, `PATCH /api/settings` | User profile, active domain, daily study budget, slot timings, timezone, theme, onboarding flag |

---

## 6. Seed Data & Domain Architecture

Seeding runs idempotently via `seed_user_workspace(db, user_id)` in `backend/app/seeds/seed_runner.py` (invoked automatically on registration/guest session/first dashboard read, or manually via `python -m app.seeds.cli`).

### The 12 Seeded Engineering Domains
1. `ai-engineering` — **6-Month AI Engineering & GenAI Mastery Roadmap** (7 phases in `roadmap_data.py`: Python & Backend, Math/ML, PyTorch/DL, GenAI & LLMs, RAG, AI Agents/LangGraph/MCP, Production AI)
2. `backend-engineering` — Backend & Distributed Systems Engineering Roadmap
3. `frontend-fullstack` — Frontend & Full-Stack Web Engineering Roadmap
4. `data-engineering` — Data Engineering & Lakehouse Platform Roadmap
5. `devops-cloud-sre` — DevOps, Cloud Infrastructure & SRE Roadmap
6. `system-design` — System Design & Architecture (HLD + LLD) Roadmap
7. `mobile-engineering` — Mobile Engineering (Android, iOS & Cross-Platform) Roadmap
8. `cybersecurity` — Cybersecurity & AppSec Engineering Roadmap
9. `dsa-interview-prep` — DSA & Competitive Interview Mastery Roadmap
10. `qa-sdet` — QA Automation & SDET Engineering Roadmap
11. `embedded-systems` — Embedded Systems, Firmware & IoT Roadmap
12. `behavioral-interviews` — Behavioral, System Leadership & Engineering Interviews Roadmap

Domains 2–12 are defined in `backend/app/seeds/multi_domain_roadmaps.py` alongside per-phase YouTube/course/doc resources. Additional AI/DSA resources live in `backend/app/seeds/resources_data.py`.

### Unified DSA Deduplication (`backend/app/seeds/dsa_importer.py`)
- Sources combined by `seed_dsa_problems()`: `RAW_DSA_PROBLEMS` (`dsa_data.py`) + `STRIVER_REPO_PROBLEMS` (`striver_a2z_repo_data.py`) + `STRIVER_A2Z_SUPPLEMENT` (`striver_a2z_complete_supplement.py`).
- Every problem normalizes to a `canonical_slug` (`normalize_slug()` / `extract_slug_from_url()`).
- If two sheets reference the same problem, only **one** `DSAProblem` row is created; `DSAProblemSourceMapping` stores separate sheet rows (`striver_a2z` and `neetcode_150`) with independent `sheet_section`, `sheet_step`, and completion tracking.
- Explanations without hardcoded video IDs generate channel-specific YouTube search URLs via `youtube_search_url(title, channel)` (`NeetCode`, `takeUforward`, `Kunal Kushwaha`).

---

## 7. Core Business Logic Rules

1. **Adaptive Daily Plan (`PlannerService`)**:
   - Uses `UserPreferences.timezone` (default `Asia/Kolkata`) and `active_domain_slug`.
   - Picks the next incomplete `Topic` in the active domain, `2` unsolved `DSAProblem`s ordered by fewest attempts & LeetCode number, plus a due `RevisionSchedule` or incomplete `ProjectTask`, and appends the 8-item `DEFAULT_CHECKLIST`.
   - Incomplete tasks never auto-complete when their scheduled time passes; use `/api/daily-plans/rollover` to carry unfinished tasks forward.
2. **Spaced Repetition (`RevisionService`)**:
   - Interval ladder: `SPACED_INTERVALS = [1, 3, 7, 14, 30]` days.
   - `Easy`: advances `stage_index` (`status = "Mastered"` after day 30).
   - `Moderate`: repeats current stage interval (`status = "Upcoming"`).
   - `Difficult`: resets `stage_index = 0` (`1` day, `status = "Weak"`).
   - Ratings propagate back to linked `Topic.revision_status` or `DSAProblem.status` (`Mastered` / `Needs Revision` / `Re-solved`).
3. **Overview Weighted Progress (`AnalyticsService.get_dashboard_stats`)**:
   - `overall_progress = round(ai_pct * 0.5 + dsa_pct * 0.35 + proj_pct * 0.15, 1)`
   - Study hours use `max(session_minutes, topic_minutes) / 60.0` from persisted `StudySession` and `Topic.actual_minutes_spent`.
   - GitHub pushes never auto-mark DSA problems as solved.
4. **Background Scheduling (`celery_app.py` & `tasks/scheduled.py`)**:
   - Every minute: `dispatch_due_reminders` evaluates user `ReminderRule`s (`09:00`, `09:15`, `21:30`, `22:30` defaults) in user timezone.
   - Every 30 minutes: `sync_all_github_accounts` pulls GitHub API activity as webhook fallback.
   - Sundays 20:00 `Asia/Kolkata`: `generate_weekly_summaries` posts a notification linking to `/analytics`.

---

## 8. Frontend Architecture & Design System

### App Router Pages (`frontend/src/app/`)
| Route | Page Purpose |
| :--- | :--- |
| `/` | Overview command center (weighted KPIs, Today's Mission preview, weekly study/DSA charts, heatmap) |
| `/today` | Full daily mission, live study timer, checklist, task rollover |
| `/roadmap` | All 12 domain selector + full phase/module/topic progression & external resources; links directly into `/ai-engineering?domain=...&phase=...&topic=...` and `/resources?domain=...` |
| `/ai-engineering` | **Topic Workbench** (reads `?domain=`, `?phase=`, `?topic=`, manages subtopics, status, time spent, notes, practice tasks) |
| `/dsa` | Unified Striver A2Z + NeetCode 150 explorer, filters, random practice, mock interview mode |
| `/leetcode` | LeetCode tracker focused on solved counts, difficulty splits, attempts, revision flags |
| `/resources` | Searchable resource library (reads `?domain=`, supports filtering, bookmarks, ratings, adding resources) |
| `/projects` | Portfolio project Kanban (`Backlog`, `To Do`, `In Progress`, `Testing`, `Completed`), milestones, tasks |
| `/github` | Connected GitHub OAuth account, repository tracking toggles, commit feed, contribution heatmap |
| `/revision` | Spaced repetition queue (`Due Today`, `Overdue`, `Upcoming`, `Weak`, `Mastered`) with rating actions |
| `/analytics` | Date-ranged study, DSA, AI roadmap, and GitHub analytics (`Recharts`) |
| `/settings` | Study budget, daily slots, timezone, active domain, reminder rule CRUD, theme |
| `/settings/github/callback` | Completes GitHub OAuth code/state exchange via `/api/github/connect/callback` |
| `/login`, `/register`, `/onboarding` | Auth entrypoints (`Guest Session` button calls `POST /api/auth/guest`) & profile onboarding |

### State, Styling & Navigation Details
- **State (`useUIStore`)**: Stores `theme` (`learnforge_theme` in `localStorage`), `token` (`learnforge_token` in `localStorage`), `user`, `sidebarCollapsed`, `mobileNavOpen`, `hydrated`.
- **Theme Tokens (`globals.css`)**:
  - Dark default (`.dark`): `--bg-canvas: #0c0d10`, `--bg-surface: #13151a`, `--bg-elevated: #1a1d24`, `--accent-primary: #f97316` (ember orange), `--accent-emerald: #10b981`.
  - Light mode (`:root`): `--bg-canvas: #fafaf9`, `--bg-surface: #ffffff`, `--accent-primary: #ea580c`.
- **Icons & Branding**: `BrandLogo` (`brand-logo.tsx`) renders the custom forge-spark + anvil SVG; `DomainIcon` (`domain-icon.tsx`) maps all 12 domain slugs to distinct `lucide-react` icons and color accents.
- **Navigation (`AppShell`)**: Sidebar is organized into 4 groups (`Command Center`, `Core Tracks`, `Build & Retain`, `Insights`) and includes a `Ctrl/Cmd+K` quick-jump command palette.

---

## 9. How-To Modification Playbooks

### A. Add or Edit a Roadmap Domain, Phase, or Topic
1. **For AI Engineering**: edit `ROADMAP_PHASES` in `backend/app/seeds/roadmap_data.py` and linked URLs in `backend/app/seeds/resources_data.py`.
2. **For any of the other 11 domains (or adding a 13th domain)**: edit `DOMAIN_ROADMAPS` in `backend/app/seeds/multi_domain_roadmaps.py`. Follow the existing dictionary schema (`domain_slug`, `title`, `target_role`, `description`, `duration_months`, `phases` with `modules`, `topics` tuple, and `resources`).
3. **If adding a brand-new `domain_slug`**, also add a visual entry in `DOMAIN_VISUALS` inside `frontend/src/components/ui/domain-icon.tsx`.
4. **Re-seeding note**: `_seed_single_roadmap` skips seeding a domain if that `domain_slug` already exists for a user. To test edits on existing accounts, test with a fresh guest account (`/api/auth/guest`) or delete/re-seed that domain row in the DB before running `python -m app.seeds.cli`.

### B. Add or Update DSA Problems
1. Add entries to `RAW_DSA_PROBLEMS` (`backend/app/seeds/dsa_data.py`) or via `POST /api/dsa/import` at runtime.
2. Always provide `slug` (matching LeetCode's problem slug) and `sheets` (`striver_a2z` and/or `neetcode_150`) so deduplication merges cleanly.
3. Run `python -m app.seeds.cli --email <your-email>` — `import_dsa_records` is idempotent and adds only new problems or missing sheet mappings.

### C. Add a Database Column or Table
1. Update the SQLAlchemy model in `backend/app/models/*.py` (ensure it stays imported in `backend/app/models/__init__.py`).
2. Generate a migration from `backend/`:
   ```powershell
   .\.venv\Scripts\alembic.exe revision --autogenerate -m "describe_change"
   ```
3. Review the generated script in `backend/alembic/versions/` (`render_as_batch=True` is already enabled for SQLite compatibility).
4. Apply migration:
   ```powershell
   .\.venv\Scripts\alembic.exe upgrade head
   ```
5. Update corresponding Pydantic schemas (`backend/app/schemas/*.py`) and frontend types (`frontend/src/lib/types.ts` or `frontend/src/lib/api.ts`).

### D. Add a New Backend Endpoint + Frontend Page
1. Add service method in `backend/app/services/`.
2. Add route in `backend/app/api/routers/` using `Depends(get_current_user)` and `Depends(get_db)` (register any new router in `backend/app/main.py`).
3. Create `frontend/src/app/<route>/page.tsx` wrapped in `<AppShell title="..." subtitle="...">`, calling `apiFetch` via TanStack Query (`useQuery` / `useMutation`).
4. Add the route to `NAV_GROUPS` in `frontend/src/components/layout/app-shell.tsx` if it belongs in sidebar navigation + `Ctrl/Cmd+K`.

### E. Change Theme Colors, Fonts, or Branding
- **Colors**: Edit `--bg-canvas`, `--bg-surface`, `--accent-primary`, etc. in `frontend/src/app/globals.css`.
- **Logo / Favicon**: Edit `frontend/src/components/ui/brand-logo.tsx` and `frontend/src/app/icon.svg` in sync.

### F. Adjust Daily Schedule Defaults, Spaced Repetition, or Progress Weights
- **Default study minutes / slots / reminders**: `UserPreferences` defaults in `backend/app/models/user.py` and `DEFAULT_REMINDERS` in `backend/app/services/notification_service.py` (existing users change theirs via `/settings`).
- **Spaced repetition intervals**: `SPACED_INTERVALS` in `backend/app/services/revision_service.py`.
- **Dashboard overall % weights**: `AnalyticsService.get_dashboard_stats` in `backend/app/services/analytics_service.py`.

---

## 10. Common Development & Verification Commands (Windows)

> **Windows Tip:** Use `.cmd` wrappers (`npm.cmd`, `.\node_modules\.bin\tsc.cmd`, `.\node_modules\.bin\next.cmd`) in PowerShell if execution policy blocks `.ps1` shims. Also use `--webpack` (already configured in `package.json` scripts) when building or running Next.js dev.

### Backend (`backend/`)
```powershell
# Run migrations & seed CLI
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.seeds.cli

# Run test suite
.\.venv\Scripts\python.exe -m pytest -v

# Start API server
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Frontend (`frontend/`)
```powershell
# Typecheck, lint, and production build
.\node_modules\.bin\tsc.cmd --noEmit
npm.cmd run lint
npm.cmd run build

# Start production server after build
.\node_modules\.bin\next.cmd start -p 3000
```
