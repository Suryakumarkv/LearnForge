# LearnForge — Database Backup & Recovery Procedure (Neon PostgreSQL)

## 1. Automated Backups & Point-in-Time Recovery (PITR)

Neon continuously maintains WAL history for instant branching and Point-in-Time Restore:
- **Neon Console → Branches → Restore / Branch from timestamp**: Allows creating an isolated copy of production at any second within your plan's PITR retention window without touching live traffic.
- Recommended minimum retention: configure PITR window for at least 7 days before scaling user data.

---

## 2. Logical Backup (`pg_dump`) Procedure

Store backups encrypted outside the repository (e.g., S3 / encrypted local vault). Never commit `.sql` or `.dump` files.

```bash
# Export compressed custom-format dump using direct (non-pooler) Neon URL
pg_dump "$NEON_DIRECT_DATABASE_URL" \
  --format=custom \
  --no-owner \
  --no-acl \
  --file="learnforge_$(date -u +%Y%m%d_%H%M%S).dump"
```

---

## 3. Restore Verification Drill

Test backups into a **temporary Neon branch** before restoring to production:

```bash
# Restore into staging/recovery Neon branch
pg_restore "$NEON_RECOVERY_BRANCH_URL" \
  --clean \
  --if-exists \
  --no-owner \
  --no-acl \
  learnforge_YYYYMMDD_HHMMSS.dump

# Verify Alembic version & table row counts
cd backend
DATABASE_URL="$NEON_RECOVERY_BRANCH_URL" alembic current
```

---

## 4. Safe Migration Practices

1. Migrations run automatically during Render container startup via `alembic upgrade head`.
2. **Never** run destructive `DROP TABLE` / `DROP COLUMN` migrations in the same release as code changes; always use two-phase expand/contract migrations.
3. Take a Neon instant branch snapshot before applying schema changes to production.
