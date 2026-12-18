# LearnForge — Production Deployment Guide

> Follow these exact steps to provision Neon PostgreSQL, Upstash Redis, Render (API + Cron/Worker), Vercel (Frontend), GitHub OAuth/Webhooks, and GitHub Actions CI/CD without storing any secrets in Git.

---

## 1. Accounts & Credentials Required

Before deploying, prepare accounts on:
1. **GitHub** (repo hosting, OAuth App, GitHub Actions Secrets & `production` Environment protection).
2. **Neon** (managed serverless PostgreSQL).
3. **Upstash** (managed TLS Redis).
4. **Render** (FastAPI web service, background Cron/Worker).
5. **Vercel** (Next.js 16 production & PR preview hosting).

---

## 2. Database Setup (Neon PostgreSQL)

1. Create a Neon project (Postgres 16) and database named `learnforge`.
2. Copy the **Pooled connection string** (`...-pooler...neon.tech/learnforge?sslmode=require`).
3. Verify it starts with `postgresql://` or `postgresql+psycopg://` (the backend normalizes `postgres://` and `postgresql://` automatically and sets `sslmode=require`).
4. Do **not** run development seed CLI scripts automatically on boot; Alembic migrations run cleanly via Docker `CMD` (`alembic upgrade head`). Individual users initialize their workspace curriculum when registering.

---

## 3. Redis Setup (Upstash Redis)

1. Create an Upstash Redis database in the same cloud region as Render (`us-east` or `eu-west`).
2. Copy the **`rediss://default:<PASSWORD>@<HOST>:6379`** TLS URL.
3. **Important:** Keep Upstash on logical DB `0` (leave `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` unset so they inherit `REDIS_URL` cleanly).

---

## 4. Backend & Workers Deployment (Render)

1. In Render, click **New → Blueprint** and connect your GitHub repository (`render.yaml` is at repo root).
2. Notice the Blueprint includes:
   - `learnforge-api`: FastAPI production web service (`/health` liveness check, `autoDeploy: false`).
   - `learnforge-cron-reminders` (`*/5 * * * *`) & `learnforge-cron-github-sync` (`*/30 * * * *`): Lightweight persistent scheduled tasks (avoids free-tier Upstash polling overhead).
   - `learnforge-worker`: Optional persistent Celery worker (enable only if upgrading worker plan).
3. In the Render dashboard environment manager for all services, set these secret variables:
   - `DATABASE_URL` = your Neon pooled URL (`?sslmode=require`)
   - `REDIS_URL` = your Upstash `rediss://...` URL
   - `FRONTEND_URL` = `https://learnforge.example.com` (or your Vercel domain initially)
   - `BACKEND_CORS_ORIGINS` = `["https://learnforge.example.com"]`
   - `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GITHUB_WEBHOOK_SECRET`
   - `GITHUB_REDIRECT_URI` = `https://learnforge.example.com/settings/github/callback`
4. Let Render generate strong random secrets for `SECRET_KEY`, `GITHUB_TOKEN_ENCRYPTION_KEY`, and `CRON_SECRET` (`generateValue: true` in `render.yaml`).
5. Copy your Render service public URL (e.g., `https://learnforge-api.onrender.com` or custom `https://api.learnforge.example.com`) and verify:
   - `GET https://<api-host>/health` → `200 {"status":"ok",...}`
   - `GET https://<api-host>/ready` → `200 {"status":"ready","database":{"status":"ok"},...}`

---

## 5. Frontend Deployment (Vercel)

1. In Vercel, click **Add New → Project** and import your GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Add Environment Variables for **Production** (and Preview if pointing to staging API):
   - `NEXT_PUBLIC_API_URL` = `https://api.learnforge.example.com` (your Render URL, **no trailing slash**)
   - `NEXT_PUBLIC_APP_NAME` = `LearnForge`
4. Deploy! Vercel automatically provides HTTPS and PR Preview Deployments on feature branches.

---

## 6. Custom Domain & HTTPS Placeholders

When you have a domain (e.g., `learnforge.example.com`):
1. **Vercel (`learnforge.example.com`)**: Add custom domain in Vercel Project Settings → Domains and add the requested `A` / `CNAME` DNS record at your registrar.
2. **Render (`api.learnforge.example.com`)**: Add custom domain in Render Service Settings → Custom Domains and add the `CNAME` record pointing `api` to `<service>.onrender.com`. Wait for TLS certificate issuance.
3. Update environment variables:
   - Vercel: `NEXT_PUBLIC_API_URL=https://api.learnforge.example.com` → redeploy frontend.
   - Render: `FRONTEND_URL=https://learnforge.example.com`, `BACKEND_CORS_ORIGINS=["https://learnforge.example.com"]`, `GITHUB_REDIRECT_URI=https://learnforge.example.com/settings/github/callback`.

---

## 7. GitHub OAuth & Webhook Configuration

1. Go to **GitHub Settings → Developer settings → OAuth Apps → New OAuth App**.
   - **Homepage URL**: `https://learnforge.example.com`
   - **Authorization callback URL**: `https://learnforge.example.com/settings/github/callback`
2. Paste Client ID and generate Client Secret into Render secret manager (`GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`).
3. On tracked repositories, go to **Repo Settings → Webhooks → Add webhook**:
   - **Payload URL**: `https://api.learnforge.example.com/api/github/webhook`
   - **Content type**: `application/json`
   - **Secret**: same value as `GITHUB_WEBHOOK_SECRET` on Render.
   - **Events**: Just the `push` event.

---

## 8. GitHub Actions CI/CD Secrets & Approval Gate

In GitHub Repo → **Settings → Environments**, create an environment named `production` with **Required reviewers** enabled so merges to `main` wait for manual approval before `.github/workflows/deploy.yml` promotes to production.

Add these **Repository Secrets**:
- `RENDER_DEPLOY_HOOK_URL` (from Render Service → Settings → Deploy Hook)
- `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` (from Vercel account & `.vercel/project.json`)

Add these **Repository Variables**:
- `PRODUCTION_API_URL` = `https://api.learnforge.example.com`
- `PRODUCTION_FRONTEND_URL` = `https://learnforge.example.com`

---

## 9. Post-Deployment Production Verification Checklist

Run through these checks against live URLs:
1. `curl -fsS https://api.learnforge.example.com/health` returns HTTP `200`.
2. `curl -fsS https://api.learnforge.example.com/ready` confirms `database.status == "ok"`.
3. Visit `https://learnforge.example.com` — verify HTTPS lock, CSS/fonts loaded, zero console CORS errors.
4. Register an account or launch Guest Session (`/login`), complete `/onboarding`, confirm reload persistence.
5. Verify `/roadmap` (all 12 domains load), `/ai-engineering` (toggle subtopic/notes), `/dsa` (mark problem solved), `/today` (timer & checklist).
6. Connect GitHub in `/github` (or Settings), verify callback returns to `/github`, click Sync, and test webhook delivery status `200` in GitHub Repo Webhooks UI.
7. Trigger manual notification check (`/api/notifications/evaluate-reminders`) and confirm `/analytics` charts load from Neon Postgres records.
8. Verify mobile layout responsiveness (`390px` viewport).
