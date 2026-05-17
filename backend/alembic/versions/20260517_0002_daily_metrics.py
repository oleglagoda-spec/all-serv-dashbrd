"""add daily metrics columns

Revision ID: 20260517_0002
Revises: 20260516_0001
Create Date: 2026-05-17 00:00:00
"""

from alembic import op
import sqlalchemy as sa

revision = "20260517_0002"
down_revision = "20260516_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("metric_snapshots", sa.Column("daily_followers", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("metric_snapshots", sa.Column("daily_views", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("metric_snapshots", sa.Column("daily_likes", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("metric_snapshots", sa.Column("daily_comments", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("metric_snapshots", sa.Column("daily_shares", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("metric_snapshots", sa.Column("daily_saves", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    op.drop_column("metric_snapshots", "daily_saves")
    op.drop_column("metric_snapshots", "daily_shares")
    op.drop_column("metric_snapshots", "daily_comments")
    op.drop_column("metric_snapshots", "daily_likes")
    op.drop_column("metric_snapshots", "daily_views")
    op.drop_column("metric_snapshots", "daily_followers")