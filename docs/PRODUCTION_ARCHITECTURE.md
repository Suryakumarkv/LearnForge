# LearnForge — Production Architecture

```text
                    HTTPS (Custom Domain + TLS)
   Browser ─────────────────────────────────────────────┐
                                                        ▼
                                       ┌──────────────────────────────────┐
                                       │ Vercel Edge Network              │
                                       │ learnforge.example.com           │
                                       │ Next.js 16 Frontend              │
                                       │ Security Headers + CORS Client   │
                                       └────────────────┬─────────────────┘
                                                        │ HTTPS + Bearer JWT
                                                        ▼
                                       ┌──────────────────────────────────┐
                                       │ Render Web Service               │
                                       │ api.learnforge.example.com       │
                                       │ Gunicorn + UvicornWorker (x2)    │
                                       │ /health  /ready  Rate Limiter    │
                                       └──────┬───────────────────┬───────┘
                                              │                   │
                 ┌────────────────────────────┘                   └─────────────────────────┐
                 ▼                                                                          ▼
┌─────────────────────────────────┐                                        ┌────────────────────────────────┐
│ Neon PostgreSQL (SSL Required)  │                                        │ Upstash Redis (rediss:// TLS)  │
│ Pooled Connection + Alembic     │                                        │ Single DB (0) Cache & Rate     │
│ 19 Normalized UUID Tables       │                                        │ Distributed Cron/Celery Locks  │
└─────────────────────────────────┘                                        └───────────────┬────────────────┘
                                                                                           ▲
                                                                           ┌───────────────┴────────────────┐
                                                                           │ Render Cron / Celery Worker    │
                                                                           │ Reminders (5m) · GitHub (30m)  │
                                                                           └────────────────────────────────┘
```

## Trust & Security Boundaries

1. **Public Web Tier (Vercel)**:
   - Exposes only `NEXT_PUBLIC_API_URL` (e.g., `https://api.learnforge.example.com`) and `NEXT_PUBLIC_APP_NAME`.
   - Zero backend secrets, database URLs, or GitHub client secrets exist in frontend bundles.
   - Enforces `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `Strict-Transport-Security`.

2. **API Tier (Render)**:
   - Runs as non-root user `learnforge` under `gunicorn` + `uvicorn.workers.UvicornWorker`.
   - `ENVIRONMENT=production` enforces strong `SECRET_KEY` (>= 32 chars) and PostgreSQL (`sqlite` fails fast).
   - Access tokens (`type=access`, 60 min recommended) are exchanged cleanly via `POST /api/auth/refresh` using refresh tokens (`type=refresh`, 30 days).
   - GitHub OAuth access tokens are encrypted at rest with Fernet (`enc:v1:...`) before PostgreSQL persistence and are never serialized to API responses.
   - GitHub webhooks require `X-Hub-Signature-256` HMAC validation in production and deduplicate retries via `X-GitHub-Delivery` / `external_event_id`.
   - Structured JSON logs pass through `SensitiveDataFilter` to redact tokens, secrets, and DB URL passwords.

3. **Data & Worker Tier (Neon PostgreSQL + Upstash Redis)**:
   - Neon connections require TLS (`sslmode=require`) and use SQLAlchemy `QueuePool` (`pool_pre_ping=True`, `pool_recycle=300`).
   - Upstash Redis uses `rediss://` single-DB (`0`) URLs for both cache and Celery transport (`ssl.CERT_REQUIRED`), paired with Redis NX locks to prevent duplicate scheduled executions.
