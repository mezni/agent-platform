"""add audit events

Revision ID: 0005_identity_audit_events
Revises: 0004_identity_roles
Create Date: 2026-12-31 15:05:22.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005_identity_audit_events"
down_revision: str | None = "0004_identity_roles"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

from sqlalchemy.dialects import postgresql


def upgrade() -> None:
    op.create_table(
        "audit_events",
        sa.Column(
            "event_id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("event_type", sa.String(120), nullable=False),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("outcome", sa.String(30), nullable=False),
        sa.Column(
            "actor_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
        sa.Column("actor_type", sa.String(50), nullable=False),
        sa.Column("resource_type", sa.String(100), nullable=True),
        sa.Column("resource_id", sa.String(255), nullable=True),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "correlation_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
        sa.Column(
            "execution_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
        sa.Column("source", sa.String(100), nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column(
            "metadata",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    op.create_index(
        "ix_audit_events_event_type",
        "audit_events",
        ["event_type"],
    )
    op.create_index(
        "ix_audit_events_actor_occurred",
        "audit_events",
        ["actor_id", "occurred_at"],
    )
    op.create_index(
        "ix_audit_events_resource",
        "audit_events",
        ["resource_type", "resource_id"],
    )
    op.create_index(
        "ix_audit_events_correlation",
        "audit_events",
        ["correlation_id"],
    )
    op.create_index(
        "ix_audit_events_execution",
        "audit_events",
        ["execution_id"],
    )
    op.create_index(
        "ix_audit_events_category_occurred",
        "audit_events",
        ["category", "occurred_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_audit_events_category_occurred",
        table_name="audit_events",
    )
    op.drop_index(
        "ix_audit_events_execution",
        table_name="audit_events",
    )
    op.drop_index(
        "ix_audit_events_correlation",
        table_name="audit_events",
    )
    op.drop_index(
        "ix_audit_events_resource",
        table_name="audit_events",
    )
    op.drop_index(
        "ix_audit_events_actor_occurred",
        table_name="audit_events",
    )
    op.drop_index(
        "ix_audit_events_event_type",
        table_name="audit_events",
    )
    op.drop_table("audit_events")
