# LearnForge

[![LearnForge CI Pipeline](https://github.com/Suryakumarkv/LearnForge/actions/workflows/ci.yml/badge.svg)](https://github.com/Suryakumarkv/LearnForge/actions/workflows/ci.yml)
[![LearnForge CD Pipeline](https://github.com/Suryakumarkv/LearnForge/actions/workflows/deploy.yml/badge.svg)](https://github.com/Suryakumarkv/LearnForge/actions/workflows/deploy.yml)

Personal AI Engineering + Java DSA Learning Management Platform.

> **Documentation:**
> - Developer Architecture & Change Playbooks: [docs/REFERENCE.md](docs/REFERENCE.md)
> - Code Quality & Health Audit Report: [docs/HEALTH_AUDIT.md](docs/HEALTH_AUDIT.md)
> - Production Audit Report: [docs/DEPLOYMENT_AUDIT.md](docs/DEPLOYMENT_AUDIT.md)
> - Production Architecture: [docs/PRODUCTION_ARCHITECTURE.md](docs/PRODUCTION_ARCHITECTURE.md)
> - Deployment Guide (Vercel + Render + Neon + Upstash): [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
> - Backup & Recovery: [docs/DATABASE_BACKUP_RECOVERY.md](docs/DATABASE_BACKUP_RECOVERY.md)
> - Rollback Runbook: [docs/ROLLBACK.md](docs/ROLLBACK.md)

## Architecture

- **Frontend**: Next.js 16 (App Router), React 19, TypeScript (strict), Tailwind CSS, Radix UI, Framer Motion, TanStack Query, Zustand, React Hook Form + Zod, Recharts, Lucide Icons.
- **Backend**: FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, PostgreSQL (with SQLite local fallback), Redis + Celery / Celery Beat, JWT authentication (`PyJWT` + `bcrypt`), GitHub OAuth & REST API + HMAC-SHA256 webhooks.

## Project Structure

```text
learnforge/
├── .env.example
├── docker-compose.yml
├── README.md
├── .github/workflows/ci.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/11901ae8e5b8_initial_schema.py
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          (config, database, security, logging, redis_client, celery_app)
│   │   ├── models/        (user, roadmap, resource, dsa, planner, revision, project, github, notification)
│   │   ├── schemas/       (auth, roadmap, dsa, planner, github, projects_analytics)
│   │   ├── repositories/  (user_repository)
│   │   ├── services/      (auth, roadmap, dsa, planner, revision, notification, github, project, analytics, settings)
│   │   ├── api/routers/   (auth, dashboard, roadmaps, phases, topics, resources, daily_plans, study_sessions, dsa, revisions, github, projects, analytics, notifications, settings)
│   │   ├── seeds/         (roadmap_data, resources_data, dsa_data, dsa_importer, projects_data, seed_runner, cli)
│   │   └── tasks/         (scheduled Celery Beat tasks)
│   └── tests/             (test_auth, test_roadmap_resources, test_dsa, test_planner_revision_notifications, test_github, test_projects_analytics_settings)
└── frontend/
    ├── Dockerfile
    ├── package.json
    └── src/
        ├── app/           (login, register, onboarding, /, roadmap, today, ai-engineering, dsa, leetcode, resources, projects, github, revision, analytics, settings, settings/github/callback)
        ├── components/    (providers, layout/app-shell, ui/*)
        ├── lib/           (api, types, utils)
        └── stores/        (ui-store)
```

## Quick Start (Docker Compose — Production Stack)

1. Copy `.env.example` to `.env` and set `SECRET_KEY` (and optional GitHub OAuth credentials):
   ```bash
   cp .env.example .env
   ```
2. Start PostgreSQL, Redis, FastAPI, Celery Worker, Celery Beat, and Next.js:
   ```bash
   docker compose up --build
   ```
3. Open:
   - Frontend: `http://localhost:3000`
   - FastAPI Swagger Docs: `http://localhost:8000/docs`

## Local Development (Without Docker)

### Backend

```powershell
cd backend
.\.venv\Scripts\activate
alembic upgrade head
python -m app.seeds.cli
uvicorn app.main:app --reload --port 8000
```

Run backend tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Run typecheck & production build:

```powershell
npx tsc --noEmit
npm run lint
npm run build
```

## GitHub OAuth & Webhook Setup

1. Create a GitHub OAuth App at **GitHub Settings → Developer settings → OAuth Apps**.
2. Set **Authorization callback URL** to `http://localhost:3000/settings/github/callback`.
3. Add `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, and `GITHUB_WEBHOOK_SECRET` to `.env`.
4. Optionally point a GitHub repository push webhook to `POST /api/github/webhook` with `application/json` and the same `GITHUB_WEBHOOK_SECRET`.
5. Tokens remain exclusively server-side and are never exposed to frontend responses.

## CI/CD Pipeline (GitHub Actions)

- **Continuous Integration ([.github/workflows/ci.yml](.github/workflows/ci.yml))**: Runs on every push and pull request to `main`/`master`:
  - `backend-checks`: `ruff check app tests`, `alembic upgrade head`, `alembic check`, `pytest -v`, and `pip-audit`.
  - `frontend-checks`: `tsc --noEmit`, `npm run lint`, `npm run build`, and `npm audit`.
  - `docker-build-validate`: `docker compose config --quiet` plus build validation for both `backend/Dockerfile` and `frontend/Dockerfile`.
  - `deploy-preview`: Automated Vercel PR preview deployments when `VERCEL_TOKEN`, `VERCEL_ORG_ID`, and `VERCEL_PROJECT_ID` secrets are set.
- **Continuous Deployment ([.github/workflows/deploy.yml](.github/workflows/deploy.yml))**: Runs on approved pushes to `main` (guarded by the `production` GitHub Environment), triggers Render backend (`RENDER_DEPLOY_HOOK_URL`) and Vercel production (`VERCEL_TOKEN`), and verifies `/health`, `/ready`, and frontend HTTP status.
