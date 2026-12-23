"""add_job_tracker_domain

Revision ID: 7c3e9a1f4d20
Revises: 4a9d2f1c8b03
Create Date: 2026-12-23 14:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "7c3e9a1f4d20"
down_revision: Union[str, None] = "4a9d2f1c8b03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "jt_companies",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("careers_url", sa.String(length=500), nullable=False),
        sa.Column("website_url", sa.String(length=500), nullable=False),
        sa.Column("industry", sa.String(length=120), nullable=False),
        sa.Column("location", sa.String(length=160), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "name", name="uq_jt_company_user_name"),
    )
    with op.batch_alter_table("jt_companies", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_jt_companies_user_id"), ["user_id"], unique=False)

    op.create_table(
        "jt_job_applications",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("company_name", sa.String(length=160), nullable=False),
        sa.Column("job_title", sa.String(length=200), nullable=False),
        sa.Column("job_description", sa.Text(), nullable=False),
        sa.Column("job_posting_url", sa.String(length=500), nullable=False),
        sa.Column("company_careers_url", sa.String(length=500), nullable=False),
        sa.Column("location", sa.String(length=160), nullable=False),
        sa.Column("work_mode", sa.String(length=40), nullable=False),
        sa.Column("salary_package", sa.String(length=120), nullable=False),
        sa.Column("date_applied", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("personal_notes", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["jt_companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("jt_job_applications", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_jt_job_applications_company_id"), ["company_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_job_applications_company_name"), ["company_name"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_job_applications_date_applied"), ["date_applied"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_job_applications_status"), ["status"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_job_applications_user_id"), ["user_id"], unique=False)

    op.create_table(
        "jt_application_status_history",
        sa.Column("application_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("from_status", sa.String(length=50), nullable=True),
        sa.Column("to_status", sa.String(length=50), nullable=False),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["jt_job_applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("jt_application_status_history", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_jt_application_status_history_application_id"), ["application_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_application_status_history_user_id"), ["user_id"], unique=False)

    op.create_table(
        "jt_interviews",
        sa.Column("application_id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("interview_round", sa.String(length=120), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("meeting_link", sa.String(length=500), nullable=False),
        sa.Column("preparation_notes", sa.Text(), nullable=False),
        sa.Column("reminder_enabled", sa.Boolean(), nullable=False),
        sa.Column("reminder_minutes_before", sa.Integer(), nullable=False),
        sa.Column("feedback", sa.Text(), nullable=False),
        sa.Column("outcome", sa.String(length=40), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["jt_job_applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["company_id"], ["jt_companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("jt_interviews", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_jt_interviews_application_id"), ["application_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_interviews_company_id"), ["company_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_interviews_outcome"), ["outcome"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_interviews_scheduled_at"), ["scheduled_at"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_interviews_user_id"), ["user_id"], unique=False)

    op.create_table(
        "jt_company_prep_resources",
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("application_id", sa.Uuid(), nullable=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=60), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("url", sa.String(length=500), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.Column("is_completed", sa.Boolean(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["jt_job_applications.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["company_id"], ["jt_companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("jt_company_prep_resources", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_jt_company_prep_resources_application_id"), ["application_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_company_prep_resources_category"), ["category"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_company_prep_resources_company_id"), ["company_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_jt_company_prep_resources_user_id"), ["user_id"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("jt_company_prep_resources", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_jt_company_prep_resources_user_id"))
        batch_op.drop_index(batch_op.f("ix_jt_company_prep_resources_company_id"))
        batch_op.drop_index(batch_op.f("ix_jt_company_prep_resources_category"))
        batch_op.drop_index(batch_op.f("ix_jt_company_prep_resources_application_id"))
    op.drop_table("jt_company_prep_resources")

    with op.batch_alter_table("jt_interviews", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_jt_interviews_user_id"))
        batch_op.drop_index(batch_op.f("ix_jt_interviews_scheduled_at"))
        batch_op.drop_index(batch_op.f("ix_jt_interviews_outcome"))
        batch_op.drop_index(batch_op.f("ix_jt_interviews_company_id"))
        batch_op.drop_index(batch_op.f("ix_jt_interviews_application_id"))
    op.drop_table("jt_interviews")

    with op.batch_alter_table("jt_application_status_history", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_jt_application_status_history_user_id"))
        batch_op.drop_index(batch_op.f("ix_jt_application_status_history_application_id"))
    op.drop_table("jt_application_status_history")

    with op.batch_alter_table("jt_job_applications", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_jt_job_applications_user_id"))
        batch_op.drop_index(batch_op.f("ix_jt_job_applications_status"))
        batch_op.drop_index(batch_op.f("ix_jt_job_applications_date_applied"))
        batch_op.drop_index(batch_op.f("ix_jt_job_applications_company_name"))
        batch_op.drop_index(batch_op.f("ix_jt_job_applications_company_id"))
    op.drop_table("jt_job_applications")

    with op.batch_alter_table("jt_companies", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_jt_companies_user_id"))
    op.drop_table("jt_companies")
