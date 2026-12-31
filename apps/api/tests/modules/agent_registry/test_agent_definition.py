from pathlib import Path

import pytest
from pydantic import ValidationError

from agent_platform.modules.agent_registry.application.yaml_loader import (
    load_agent_yaml,
    parse_agent_yaml,
)
from agent_platform.modules.agent_registry.domain.enums import AgentStatus

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_load_code_review_definition() -> None:
    definition = load_agent_yaml(PROJECT_ROOT / "agents/code-review/agent.yaml")

    assert definition.id == "code-review"
    assert definition.version == "1.0.0"
    assert definition.status is AgentStatus.DRAFT
    assert "code-review" in definition.capabilities
    assert definition.runtime.entrypoint == "agent:CodeReviewAgent"


def test_reject_unknown_fields() -> None:
    content = """
id: demo-agent
name: Demo Agent
description: A sufficiently long description for a test agent.
version: 1.0.0
category: testing
metadata:
  owner: test-team
capabilities: [demo]
runtime:
  type: python
  entrypoint: demo:Agent
unknown_field: true
"""
    with pytest.raises(ValidationError):
        parse_agent_yaml(content)


def test_reject_duplicate_yaml_keys() -> None:
    content = """
id: first
id: second
"""
    with pytest.raises(Exception, match="duplicate key"):
        parse_agent_yaml(content)


def test_reject_invalid_semver() -> None:
    content = """
id: demo-agent
name: Demo Agent
description: A sufficiently long description for a test agent.
version: latest
category: testing
metadata:
  owner: test-team
capabilities: [demo]
runtime:
  type: python
  entrypoint: demo:Agent
"""
    with pytest.raises(ValidationError, match="Semantic Versioning"):
        parse_agent_yaml(content)


def test_reject_invalid_entrypoint() -> None:
    content = """
id: demo-agent
name: Demo Agent
description: A sufficiently long description for a test agent.
version: 1.0.0
category: testing
metadata:
  owner: test-team
capabilities: [demo]
runtime:
  type: python
  entrypoint: InvalidEntrypoint
"""
    with pytest.raises(ValidationError, match="module:ClassName"):
        parse_agent_yaml(content)
