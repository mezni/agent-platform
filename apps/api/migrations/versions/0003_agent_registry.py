"""Add Agent Registry catalog and immutable version snapshots."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_agent_registry"
down_revision: str | None = "0002_identity"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "agents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("owner", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="draft"),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "slug ~ '^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$'", name="ck_agents_slug_kebab_case"
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'deprecated', 'archived')",
            name="ck_agents_status",
        ),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_agents_slug"),
    )
    op.create_index("ix_agents_status", "agents", ["status"], unique=False)
    op.create_index("ix_agents_owner", "agents", ["owner"], unique=False)

    op.create_table(
        "agent_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("agent_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="draft"),
        sa.Column("definition", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("definition_sha256", sa.String(length=64), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'deprecated', 'archived')",
            name="ck_agent_versions_status",
        ),
        sa.ForeignKeyConstraint(["agent_id"], ["agents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("agent_id", "version", name="uq_agent_versions_agent_version"),
    )
    op.create_index(
        "ix_agent_versions_agent_status", "agent_versions", ["agent_id", "status"], unique=False
    )
    op.create_index(
        "ix_agent_versions_published_at", "agent_versions", ["published_at"], unique=False
    )

    op.execute(
        """
        CREATE FUNCTION prevent_published_agent_version_mutation() RETURNS trigger AS $$
        BEGIN
            IF OLD.status = 'published' AND (
                NEW.agent_id IS DISTINCT FROM OLD.agent_id OR
                NEW.version IS DISTINCT FROM OLD.version OR
                NEW.definition IS DISTINCT FROM OLD.definition OR
                NEW.definition_sha256 IS DISTINCT FROM OLD.definition_sha256
            ) THEN
                RAISE EXCEPTION 'published agent versions are immutable';
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        "CREATE TRIGGER trg_agent_version_immutable BEFORE UPDATE ON agent_versions "
        "FOR EACH ROW EXECUTE FUNCTION prevent_published_agent_version_mutation()"
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_agent_version_immutable ON agent_versions")
    op.execute("DROP FUNCTION IF EXISTS prevent_published_agent_version_mutation()")
    op.drop_index("ix_agent_versions_published_at", table_name="agent_versions")
    op.drop_index("ix_agent_versions_agent_status", table_name="agent_versions")
    op.drop_table("agent_versions")
    op.drop_index("ix_agents_owner", table_name="agents")
    op.drop_index("ix_agents_status", table_name="agents")
    op.drop_table("agents")
