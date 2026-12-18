# LearnForge — Production Rollback Guide

Follow these isolated rollback steps depending on which layer introduced an issue.

---

## 1. Frontend Rollback (Vercel)

Vercel retains immutable builds for every deployment:
1. Open **Vercel Dashboard → Project → Deployments**.
2. Locate the last verified healthy `Production` deployment.
3. Click **`...` → Instant Rollback** (or **Promote to Production**).
4. Verify `https://learnforge.example.com` renders cleanly within ~5 seconds.

---

## 2. Backend API Rollback (Render)

1. Open **Render Dashboard → `learnforge-api` → Events / Deploys**.
2. Locate the previous working commit deploy and click **Rollback to this deploy** (or revert the commit on `main` and re-run GitHub Actions deploy).
3. Watch startup logs and confirm:
   - `GET https://api.learnforge.example.com/health` → `200`
   - `GET https://api.learnforge.example.com/ready` → `200`

---

## 3. Database Rollback (Alembic & Neon)

> **Warning:** Only downgrade schema if data integrity requires it; prefer rolling forward with a hotfix commit when safe.

1. First create a safety branch in Neon Console (`Create Branch from current production state`) so zero data is lost during diagnosis.
2. Check current revision:
   ```bash
   cd backend
   DATABASE_URL="$NEON_DIRECT_DATABASE_URL" alembic current
   ```
3. Step back one non-destructive revision if needed:
   ```bash
   DATABASE_URL="$NEON_DIRECT_DATABASE_URL" alembic downgrade -1
   ```
4. For severe data corruption, switch `DATABASE_URL` in Render to a Neon PITR restored branch created prior to the incident timestamp (`docs/DATABASE_BACKUP_RECOVERY.md`).

---

## 4. Redis / Secret Incident Rollback

- **Upstash Redis outage**: FastAPI automatically degrades `CacheService` and rate limiting to per-instance memory so logins and study tracking remain available (`/ready` reports `redis: unavailable` while returning DB health).
- **Exposed secret/token**: Immediately rotate `SECRET_KEY`, `GITHUB_CLIENT_SECRET`, `GITHUB_WEBHOOK_SECRET`, or `CRON_SECRET` in Render secrets, redeploy `learnforge-api`, and revoke active GitHub OAuth grants in GitHub App settings.
