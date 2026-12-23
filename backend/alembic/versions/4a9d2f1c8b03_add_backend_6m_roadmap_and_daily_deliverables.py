"""add_backend_6m_roadmap_and_daily_deliverables

Revision ID: 4a9d2f1c8b03
Revises: 098fcf10833f
Create Date: 2026-12-22 21:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "4a9d2f1c8b03"
down_revision: Union[str, None] = "098fcf10833f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "backend_plan_configs",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("current_week", sa.Integer(), nullable=False),
        sa.Column("daily_backend_minutes", sa.Integer(), nullable=False),
        sa.Column("daily_dsa_minutes", sa.Integer(), nullable=False),
        sa.Column("daily_project_minutes", sa.Integer(), nullable=False),
        sa.Column("daily_revision_minutes", sa.Integer(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("backend_plan_configs", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_backend_plan_configs_user_id"), ["user_id"], unique=True)

    op.create_table(
        "backend_milestones",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("month_number", sa.Integer(), nullable=False),
        sa.Column("month_title", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("is_completed", sa.Boolean(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "order_index", name="uq_backend_milestone_user_order"),
    )
    with op.batch_alter_table("backend_milestones", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_backend_milestones_user_id"), ["user_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_backend_milestones_month_number"), ["month_number"], unique=False)

    op.create_table(
        "backend_skill_progress",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("section_type", sa.String(length=40), nullable=False),
        sa.Column("section_key", sa.String(length=80), nullable=False),
        sa.Column("item_key", sa.String(length=140), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("is_completed", sa.Boolean(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "item_key", name="uq_backend_skill_user_key"),
    )
    with op.batch_alter_table("backend_skill_progress", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_backend_skill_progress_user_id"), ["user_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_backend_skill_progress_section_type"), ["section_type"], unique=False)
        batch_op.create_index(batch_op.f("ix_backend_skill_progress_section_key"), ["section_key"], unique=False)

    op.create_table(
        "daily_deliverables",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("deliverable_date", sa.Date(), nullable=False),
        sa.Column("week_number", sa.Integer(), nullable=False),
        sa.Column("month_number", sa.Integer(), nullable=False),
        sa.Column("track", sa.String(length=30), nullable=False),
        sa.Column("title", sa.String(length=240), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("acceptance_criteria", sa.Text(), nullable=False),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False),
        sa.Column("actual_minutes", sa.Integer(), nullable=False),
        sa.Column("is_completed", sa.Boolean(), nullable=False),
        sa.Column("proof_note", sa.Text(), nullable=False),
        sa.Column("github_url", sa.String(length=500), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_custom", sa.Boolean(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("daily_deliverables", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_daily_deliverables_user_id"), ["user_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_daily_deliverables_deliverable_date"), ["deliverable_date"], unique=False)
        batch_op.create_index(batch_op.f("ix_daily_deliverables_track"), ["track"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("daily_deliverables", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_daily_deliverables_track"))
        batch_op.drop_index(batch_op.f("ix_daily_deliverables_deliverable_date"))
        batch_op.drop_index(batch_op.f("ix_daily_deliverables_user_id"))
    op.drop_table("daily_deliverables")

    with op.batch_alter_table("backend_skill_progress", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_backend_skill_progress_section_key"))
        batch_op.drop_index(batch_op.f("ix_backend_skill_progress_section_type"))
        batch_op.drop_index(batch_op.f("ix_backend_skill_progress_user_id"))
    op.drop_table("backend_skill_progress")

    with op.batch_alter_table("backend_milestones", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_backend_milestones_month_number"))
        batch_op.drop_index(batch_op.f("ix_backend_milestones_user_id"))
    op.drop_table("backend_milestones")

    with op.batch_alter_table("backend_plan_configs", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_backend_plan_configs_user_id"))
    op.drop_table("backend_plan_configs")
