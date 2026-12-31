from pathlib import Path
from typing import Any

import yaml
from yaml.constructor import ConstructorError
from yaml.nodes import MappingNode

from agent_platform.modules.agent_registry.domain.definition import AgentDefinition


class DuplicateKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""


def _construct_mapping(
    loader: DuplicateKeySafeLoader, node: MappingNode, deep: bool = False
) -> dict:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"duplicate key {key!r} is not allowed",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


DuplicateKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_mapping,
)


def parse_agent_yaml(content: str) -> AgentDefinition:
    """Parse and validate one agent YAML definition without executing YAML tags."""
    raw = yaml.load(content, Loader=DuplicateKeySafeLoader)
    if not isinstance(raw, dict):
        raise ValueError("agent YAML document must contain a mapping at its root")
    return AgentDefinition.model_validate(raw)


def load_agent_yaml(path: str | Path) -> AgentDefinition:
    """Load an agent definition from a UTF-8 YAML file."""
    file_path = Path(path)
    return parse_agent_yaml(file_path.read_text(encoding="utf-8"))
