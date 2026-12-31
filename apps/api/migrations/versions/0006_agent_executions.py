"""add agent execution and trace persistence

Revision ID: 0006_agent_executions
Revises: 0005_identity_audit_events
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006_agent_executions"
down_revision: str | None = "0005_identity_audit_events"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "agent_executions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("agent_slug", sa.String(80), nullable=False),
        sa.Column("agent_version", sa.String(64), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("input_data", postgresql.JSONB(), nullable=False),
        sa.Column("output_data", postgresql.JSONB(), nullable=True),
        sa.Column("error_code", sa.String(80), nullable=True),
        sa.Column("error_message", sa.String(1000), nullable=True),
        sa.Column(
            "requested_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("correlation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('queued', 'running', 'succeeded', 'failed', 'cancelled')",
            name="ck_agent_executions_status",
        ),
    )
    op.create_index(
        "ix_agent_executions_requested_created", "agent_executions", ["requested_by", "created_at"]
    )
    op.create_index(
        "ix_agent_executions_agent_created", "agent_executions", ["agent_slug", "created_at"]
    )
    op.create_index("ix_agent_executions_correlation", "agent_executions", ["correlation_id"])
    op.create_index(
        "ix_agent_executions_status_created", "agent_executions", ["status", "created_at"]
    )
    op.create_table(
        "agent_execution_trace_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "execution_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("agent_executions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(40), nullable=False),
        sa.Column("message", sa.String(500), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "metadata", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
    )
    op.create_index(
        "ix_execution_trace_execution_time",
        "agent_execution_trace_events",
        ["execution_id", "occurred_at"],
    )
    op.create_index("ix_execution_trace_event_type", "agent_execution_trace_events", ["event_type"])


def downgrade() -> None:
    op.drop_index("ix_execution_trace_event_type", table_name="agent_execution_trace_events")
    op.drop_index("ix_execution_trace_execution_time", table_name="agent_execution_trace_events")
    op.drop_table("agent_execution_trace_events")
    op.drop_index("ix_agent_executions_status_created", table_name="agent_executions")
    op.drop_index("ix_agent_executions_correlation", table_name="agent_executions")
    op.drop_index("ix_agent_executions_agent_created", table_name="agent_executions")
    op.drop_index("ix_agent_executions_requested_created", table_name="agent_executions")
    op.drop_table("agent_executions")
