"""add identity user roles

Revision ID: 0004_identity_roles
Revises: 0003_agent_registry
Create Date: 2026-12-31 12:42:27.562151
"""

import sqlalchemy as sa
from alembic import op

revision = "0004_identity_roles"
down_revision = "0003_agent_registry"
branch_labels = None
depends_on = None


from sqlalchemy.dialects import postgresql


def upgrade() -> None:
    op.create_table(
        "user_roles",
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column(
            "role",
            sa.String(length=50),
            nullable=False,
        ),
        sa.Column(
            "assigned_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "assigned_by",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["assigned_by"],
            ["users.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("user_id", "role"),
    )


def downgrade() -> None:
    op.drop_table("user_roles")
