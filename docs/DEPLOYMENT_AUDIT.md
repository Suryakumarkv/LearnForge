# LearnForge — Production Deployment Readiness Audit Report

> **Audit Scope:** Full inspection of `frontend/`, `backend/`, `alembic/`, `docker-compose.yml`, `.env.example`, `.github/workflows/ci.yml`, GitHub OAuth/webhooks, Redis/Celery workers, and authentication prior to production hardening.

---

## 1. Audited Application Inventory

- **Frontend (`frontend/`)**: Next.js `16.5.3` (App Router, React `19.3.1`, TypeScript strict, Tailwind CSS v4 via `@tailwindcss/postcss`, TanStack Query v5, Zustand v5). Build currently uses `--webpack` because Turbopack hits sandbox loopback `EACCES` issues on Windows.
- **Backend (`backend/`)**: FastAPI, SQLAlchemy `2.0`, Alembic, Pydantic v2, PyJWT + bcrypt, `httpx`, Celery `5.4+`, Redis `5.2+`.
- **Database**: 19 normalized SQLAlchemy models using UUID v4 primary keys and 3 Alembic revisions (`11901ae8e5b8`, `27c9b6e78559`, `098fcf10833f`).
- **CI/CD (`.github/workflows/ci.yml`)**: Runs `alembic upgrade head`, `pytest -v`, `tsc --noEmit`, `npm run lint`, and `npm run build`.

---

## 2. Critical Production Gaps Identified

### A. Hardcoded Localhost URLs & Dev Defaults
| Location | Current Value | Risk / Production Impact |
| :--- | :--- | :--- |
| `backend/app/core/config.py:23` | `secret_key = "learnforge-dev-secret-change-in-production-min-32-chars"` | Weak static fallback could allow forged JWTs if `SECRET_KEY` is omitted in production. |
| `backend/app/core/config.py:33` | `database_url = "sqlite:///./learnforge.db"` | Ephemeral local SQLite breaks persistence on Render/containers. |
| `backend/app/core/config.py:27-31, 41` | `frontend_url`, `backend_cors_origins`, `github_redirect_uri` default to `http://localhost:3000` | OAuth redirects and CORS fail against Vercel / custom production domains. |
| `frontend/src/lib/api.ts:2` | `process.env.NEXT_PUBLIC_API_URL \|\| "http://localhost:8000"` | Browser builds without `NEXT_PUBLIC_API_URL` silently attempt requests to `localhost:8000`. |

### B. Database Connection, Pooling & Startup Behavior
1. **Unconditional `create_all` (`backend/app/main.py:41`)**: Runs `Base.metadata.create_all(bind=engine)` on every worker boot, risking multi-worker races and bypassing Alembic migration validation in production.
2. **Neon PostgreSQL URL & Pool Compatibility (`backend/app/core/database.py`)**: Does not normalize `postgres://` or `postgresql://` URIs to `postgresql+psycopg://`, nor configure PostgreSQL pooling (`pool_size`, `max_overflow`, `pool_recycle`, `pool_timeout`) for Neon pooled endpoints with `sslmode=require`.
3. **Missing Liveness vs Readiness Split (`backend/app/main.py:79`)**: Only `GET /api/health` exists; missing `GET /health` (app liveness) and `GET /ready` (verified PostgreSQL `SELECT 1` + Redis availability without leaking credentials).

### C. Redis & Celery vs Upstash Serverless Redis Compatibility
1. **Logical DB Indexes `/0`, `/1`, `/2` (`config.py:35-37`, `.env.example:19-21`)**: Upstash Redis **does not support multiple logical Redis DB indexes (`SELECT 1` / `SELECT 2`)**. Using `/1` or `/2` breaks Celery worker and result backend connections on Upstash.
2. **TLS (`rediss://`) & Serverless Command Limits**: Celery connecting to `rediss://` requires explicit SSL configuration (`ssl_cert_reqs`). Additionally, Celery Beat running `minute="*"` + worker `BRPOP` polling generates high Redis command volume against Upstash quotas; a secured HTTP cron trigger endpoint (`/api/internal/cron/tick`) or adjusted Beat cadence is needed for cost-effective hosting on Render + Upstash.
3. **Missing Retry & Idempotency Guards (`backend/app/tasks/scheduled.py`)**: Tasks lack `autoretry_for`, exponential backoff, `acks_late`, and distributed lock deduplication across overlapping workers.

### D. GitHub OAuth, Token Storage & Webhook Hardening
1. **Plaintext Token Persistence (`backend/app/services/github_service.py:134`)**: `access_token_encrypted` currently stores the raw GitHub OAuth token unencrypted.
2. **Optional Webhook Secret Bypass (`backend/app/services/github_service.py:304`)**: If `GITHUB_WEBHOOK_SECRET` is empty, `POST /api/github/webhook` accepts unsigned payloads. Production must enforce signature verification strictly.
3. **Duplicate Webhook Delivery Failures (`backend/app/services/github_service.py:326-335`)**: Retried GitHub webhook deliveries with the same `after` SHA or `X-GitHub-Delivery` collide on `uq_github_event_user_ext` and throw `500 IntegrityError` instead of idempotently returning `200`.
4. **Rate-Limit & Revoked Token Handling (`backend/app/services/github_service.py:173-186`)**: Non-200 GitHub API responses (`401` revoked token, `403`/`429` rate limit) are silently ignored without surfacing reconnect prompts or backoff handling.

### E. Security, Auth, Logging & Deployment Ops
1. **No Rate Limiting**: Auth routes (`/api/auth/login`, `/register`, `/guest`) and webhooks lack request throttling.
2. **No Token Refresh Endpoint**: Long-lived single 7-day tokens have no explicit `POST /api/auth/refresh` endpoint or token-type claim separation (`"type": "access"` / `"type": "refresh"`).
3. **No Sensitive Log Redaction (`backend/app/core/logging.py`)**: Secrets or Authorization tokens in exception strings are not scrubbed before structured JSON logging.
4. **Single-Process Root Container (`backend/Dockerfile`)**: Runs single-worker `uvicorn` as root without `gunicorn`, healthcheck, or graceful timeouts.
5. **Missing Platform Configs & Docs**: Missing `render.yaml`, `vercel.json` (security headers), `.github/workflows/deploy.yml`, vulnerability scans, backup/recovery runbook, and rollback guide.

---

## 3. Remediation Plan (Executed Sequentially)

1. Harden backend `config.py`, `database.py`, `security.py`, `logging.py`, rate limiting, `GET /health` & `GET /ready`, and `backend/Dockerfile` (`gunicorn` + non-root user).
2. Make Redis (`rediss://` single-DB), Celery Beat/Worker (SSL + retries + Redis lock deduplication + `/api/internal/cron/tick`), and GitHub integration (Fernet token encryption at rest, strict production webhook HMAC, delivery deduplication, `401`/`403`/`429` handling) production-ready.
3. Harden Next.js for Vercel (`next.config.ts` security headers, `vercel.json`, runtime API URL safety, `frontend/Dockerfile` optimization).
4. Add `render.yaml`, hardened `.env.example`, `docker-compose.yml`, `.github/workflows/ci.yml` (lint + security scans + Docker check + tests), and `.github/workflows/deploy.yml`.
5. Author `docs/DEPLOYMENT.md`, `docs/DATABASE_BACKUP_RECOVERY.md`, `docs/ROLLBACK.md`, and `docs/PRODUCTION_ARCHITECTURE.md`, and run all tests and builds.
