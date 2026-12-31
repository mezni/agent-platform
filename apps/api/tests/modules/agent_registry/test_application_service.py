from pathlib import Path
from uuid import uuid4

from agent_platform.modules.agent_registry.application.service import AgentRegistryService
from agent_platform.modules.agent_registry.application.yaml_loader import load_agent_yaml
from agent_platform.modules.agent_registry.domain.definition import AgentDefinition


def _definition() -> AgentDefinition:
    return load_agent_yaml(Path(__file__).resolve().parents[5] / "agents/code-review/agent.yaml")


def test_version_snapshot_is_json_serializable_and_hashed() -> None:
    definition = _definition()
    record = AgentRegistryService._make_version(
        agent_id=uuid4(), definition=definition, created_by=None
    )

    assert record.version == definition.version
    assert record.definition["id"] == definition.id
    assert len(record.definition_sha256) == 64
    assert (
        record.definition_sha256
        == AgentRegistryService._make_version(
            agent_id=record.agent_id, definition=definition, created_by=None
        ).definition_sha256
    )


def test_version_snapshot_hash_changes_when_definition_changes() -> None:
    definition = _definition()
    changed = definition.model_copy(update={"description": definition.description + " Updated."})

    original = AgentRegistryService._make_version(
        agent_id=uuid4(), definition=definition, created_by=None
    )
    modified = AgentRegistryService._make_version(
        agent_id=original.agent_id, definition=changed, created_by=None
    )

    assert original.definition_sha256 != modified.definition_sha256
