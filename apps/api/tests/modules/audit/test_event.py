from datetime import UTC, datetime
from types import MappingProxyType
from uuid import uuid4

import pytest

from agent_platform.modules.audit.enums import (
    AuditEventCategory,
    AuditEventOutcome,
    AuditEventType,
)
from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.models import AuditEventModel
from agent_platform.modules.audit.schemas import AuditEventResponse


def make_event(**overrides) -> AuditEvent:
    values = {
        "event_type": AuditEventType.AGENT_CREATED,
        "category": AuditEventCategory.AGENT_REGISTRY,
        "outcome": AuditEventOutcome.SUCCESS,
        "actor_id": uuid4(),
        "resource_type": "agent",
        "resource_id": "code-review",
        "metadata": {"source": "test"},
    }
    values.update(overrides)
    return AuditEvent(**values)


def test_create_audit_event() -> None:
    event = make_event()
    assert event.event_id is not None
    assert event.occurred_at.tzinfo is not None
    assert event.event_type == AuditEventType.AGENT_CREATED


def test_audit_event_is_immutable() -> None:
    event = make_event()
    with pytest.raises(AttributeError):
        event.actor_type = "system"  # type: ignore[misc]


def test_audit_metadata_is_read_only_and_copied() -> None:
    original = {"source": "test"}
    event = make_event(metadata=original)
    original["source"] = "changed"
    assert event.metadata["source"] == "test"
    assert isinstance(event.metadata, MappingProxyType)
    with pytest.raises(TypeError):
        event.metadata["source"] = "changed"  # type: ignore[index]


def test_audit_event_requires_timezone_aware_timestamp() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        make_event(occurred_at=datetime(2026, 1, 1))


def test_audit_event_rejects_empty_actor_type() -> None:
    with pytest.raises(ValueError, match="actor_type"):
        make_event(actor_type=" ")


def test_audit_response_reads_sqlalchemy_metadata_attribute() -> None:
    event_id = uuid4()
    record = AuditEventModel(
        event_id=event_id,
        event_type=AuditEventType.AGENT_CREATED.value,
        category=AuditEventCategory.AGENT_REGISTRY.value,
        outcome=AuditEventOutcome.SUCCESS.value,
        actor_type="user",
        severity="info",
        occurred_at=datetime.now(UTC),
        event_metadata={"source": "test"},
    )
    response = AuditEventResponse.model_validate(record)
    assert response.event_id == event_id
    assert response.metadata == {"source": "test"}
