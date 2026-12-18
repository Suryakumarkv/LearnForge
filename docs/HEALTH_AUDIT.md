# LearnForge — Code Quality & Health Audit Report

> **Audit Date:** 2026-12-18  
> **Scope:** Full-stack inspection covering frontend (`frontend/`), backend (`backend/`), SQLite/PostgreSQL migrations (`backend/alembic/`), GitHub OAuth/webhooks, Redis/Celery workers, seed integrity (12 roadmaps + 469 DSA problems), security, and CI/CD infrastructure.

---

## Overall Status: **HEALTHY (Verified Locally)**

All critical/high issues found during this audit (plus security hardening from the deployment audit) have been safely resolved with regression tests passing (`20/20` backend `pytest`, `0` Ruff errors, `0` Alembic drift, `0` TypeScript/ESLint errors, `20/20` Next.js production routes built, `0` `npm audit` vulnerabilities).

---

## Findings & Fixes Applied

| Severity | Area | Finding & Root Cause | Status & Fix |
| :--- | :--- | :--- | :--- |
| **Critical** *(Fixed prior step)* | Auth / Secrets / DB Guard | `SECRET_KEY` and `SQLite` defaults could boot in `production` if env vars were missing | **Fixed** in `backend/app/core/config.py` (`validate_production_config()`) |
| **Critical** *(Fixed prior step)* | GitHub OAuth Security | `GitHubAccount.access_token_encrypted` previously stored raw GitHub OAuth tokens in plaintext | **Fixed** using Fernet encryption (`enc:v1:...`) in `backend/app/core/security.py` + `github_service.py` |
| **Critical** *(Fixed prior step)* | GitHub Webhooks | Duplicate webhook deliveries caused `500 IntegrityError` on `uq_github_event_user_ext`; empty secret bypassed HMAC check | **Fixed**: strict production HMAC enforcement + `X-GitHub-Delivery` duplicate deduplication returning HTTP `200` |
| **High** | Slow Endpoints & Write Amplification | `AnalyticsService.get_dashboard_stats`, `RoadmapService` (`list_domain_roadmaps`, `get_active_roadmap`, `list_resources`), and `PlannerService._generate_daily_plan` called full `seed_user_workspace` / `seed_roadmap_and_resources` unconditionally on every read (scanning 544+ seed records and issuing `db.commit()` on `GET` requests) | **Fixed**: added lightweight existence/`COUNT(*)` `_ensure_seeded` guards in `analytics_service.py`, `roadmap_service.py`, and `planner_service.py` |
| **High** | N+1 Query in Analytics | `AnalyticsService.get_analytics` executed a `SELECT * FROM topics` inside a Python loop for every roadmap phase | **Fixed** via `selectinload(RoadmapPhase.topics)` in `analytics_service.py` |
| **Medium** | Timezone Drift (`Asia/Kolkata` vs UTC) | `AnalyticsService`, `RevisionService`, `GitHubService`, `DSAService`, and `RoadmapService` used `date.today()` (UTC server time on Render), causing a 5.5-hour date mismatch vs `Asia/Kolkata` between `00:00–05:30 IST`; `PlannerService` also duplicated timezone logic | **Fixed**: extracted shared `get_user_local_date(db, user_id)` in `backend/app/services/time_utils.py` and updated all services |
| **Medium** | Performance in DSA Random & Mock Interview | `DSAService.get_random_problem` and `generate_mock_interview` called `list_problems()`, eagerly loading all `DSAAttempt` relationships for all 469 rows just to pick 1–3 items | **Fixed**: queried problems with `source_mappings` only (`selectinload(DSAProblem.source_mappings)`) directly |
| **Medium** | Frontend Silent Errors | `frontend/src/app/analytics/page.tsx` stayed in loading state forever on `isError`; `frontend/src/app/github/page.tsx` hid `syncMutation`/`recordMutation` failures (e.g. `401` reconnect / `429` rate limit) | **Fixed**: added explicit `isError` / error banners on both pages |
| **Low** | Unused Component | `frontend/src/components/layout/section-placeholder.tsx` (`SectionPlaceholder`) had 0 imports anywhere | **Removed** dead placeholder file |

---

## Audit Verification Summary Across All 20 Checklist Items

1. **Broken API calls**: Checked all 81 `apiFetch` call sites across `frontend/src/` against FastAPI router definitions — all routes and query parameter names match (`/api/analytics?days=...`, `/api/roadmaps?domain=...`, `/api/daily-plans/today?domain=...`, etc.).
2. **Frontend console / runtime errors**: `SectionPlaceholder` dead code removed; error banners added to `/analytics` and `/github`.
3. **Python exceptions**: Verified 20/20 tests pass without unhandled exceptions (`try/except` around `ZoneInfo`, GitHub `401`/`429`, webhook JSON/IntegrityError).
4. **TypeScript errors**: `npx tsc --noEmit` → `0` errors.
5. **Dependency vulnerabilities**: `npm audit --omit=dev` → `0` vulnerabilities. (`pip-audit` configured in `.github/workflows/ci.yml`; not installed locally in `.venv`).
6. **Outdated dependencies**: `pip list --outdated` shows only `fastapi 0.168.1 → 0.168.3` (patch), `pip 26.2.2 → 26.3.1`, `python-dateutil 2.9.0.post0 → 4.0.0` (major version — intentionally not auto-upgraded).
7. **Database migration issues**: `alembic check` → `No new upgrade operations detected` (head: `098fcf10833f`). All 19 models and migrations are synchronized.
8. **Slow API endpoints**: Eliminated unconditional re-seeding on `GET`, eliminated Analytics N+1 loop, and removed unused `DSAAttempt` eager loading in `random`/`mock-interview`.
9. **Unused components**: Removed `section-placeholder.tsx`; all remaining 14 files under `src/components/` are actively imported.
10. **Duplicate code**: Consolidated timezone today lookup into `backend/app/services/time_utils.py`.
11. **Authentication vulnerabilities**: Dual `access`/`refresh` JWT types enforced in `deps.py`, rate limiter (`429` + `Retry-After`) in `rate_limit.py`, production `SECRET_KEY` enforcement.
12. **Environment config**: `.env.example`, `render.yaml`, `frontend/vercel.json`, and `docker-compose.yml` audited and synchronized; zero secrets tracked in Git.
13. **GitHub integration**: OAuth tokens encrypted (`enc:v1:...`), rate-limit `429` and revoked `401` handled cleanly, webhook HMAC + `X-GitHub-Delivery` dedupe tested.
14. **Background tasks & Notifications**: Upstash single-DB TLS (`rediss://`) fixed, Redis NX lock deduplication added, Celery retries configured, HTTP fallback `/api/internal/cron/tick` tested.
15. **Broken resource links**: Programmatic `validate_resource_url()` across all `SEED_RESOURCES` and all `DOMAIN_ROADMAPS` resources returned `0` unverified/broken links.
16. **DSA mappings**: Audited unified dataset (`544` raw entries → `469` unique `canonical_slug` rows; `453` in `striver_a2z`, `86` in `neetcode_150`, `70` shared overlap, `0` invalid topic names, `0` missing sheet mappings; `205` non-LeetCode Striver problems explicitly flagged `needs_url_verification=True` without invented URLs).

---

## Tests Executed

- **Backend**:
  - `ruff check app tests` → `All checks passed!`
  - `alembic check` → `No new upgrade operations detected.`
  - `pytest -v --tb=short` → **`20 passed in 50.26s`** (`0` failed, `0` skipped), including 7 tests in `tests/test_production_hardening.py`.
- **Frontend**:
  - `tsc --noEmit` → `0` errors
  - `npm run lint` (`eslint`) → `0` errors/warnings
  - `npm run build` (`next build --webpack`) → `0` errors, 20 static routes built

---

## Remaining Risks & Open Items

1. **NeetCode 150 Coverage Gap (`Medium`)**: Currently `86` NeetCode 150 problems are mapped in `RAW_DSA_PROBLEMS` (`453` in `striver_a2z`). The remaining ~64 NeetCode-only problems can be added incrementally via `dsa_data.py` or `POST /api/dsa/import`.
2. **Frontend Automated Component/E2E Tests (`Medium`)**: TypeScript, ESLint, and production Next.js builds run in CI, but no `vitest` / Playwright suite exists yet for client UI interactions.
3. **Production Cloud Credentials (`Manual`)**: Neon, Upstash, Render, Vercel, and GitHub OAuth credentials remain to be connected before cloud deployment.
4. **Live Server-Side `pip-audit` (`Low`)**: Run in GitHub Actions PR workflow (`ci.yml`); not executed locally yet because `pip-audit` is not in `.venv`.
