from sqlalchemy import UniqueConstraint

from agent_platform.infrastructure.database.base import Base
from agent_platform.modules.agent_registry.infrastructure.models import (
    AgentRecord,
    AgentVersionRecord,
)


def test_agent_registry_tables_are_registered_in_metadata() -> None:
    assert "agents" in Base.metadata.tables
    assert "agent_versions" in Base.metadata.tables


def test_agent_slug_is_unique() -> None:
    constraints = AgentRecord.__table__.constraints
    assert any(
        isinstance(item, UniqueConstraint)
        and tuple(column.name for column in item.columns) == ("slug",)
        for item in constraints
    )


def test_agent_version_is_unique_per_agent() -> None:
    constraints = AgentVersionRecord.__table__.constraints
    assert any(
        isinstance(item, UniqueConstraint)
        and tuple(column.name for column in item.columns) == ("agent_id", "version")
        for item in constraints
    )


def test_version_definition_uses_postgresql_jsonb() -> None:
    column_type = AgentVersionRecord.__table__.c.definition.type
    assert column_type.__class__.__name__ == "JSONB"
