from datetime import datetime
from uuid import uuid4

import pytest

from agent_platform.modules.audit.enums import (
    AuditEventCategory,
    AuditEventOutcome,
    AuditEventType,
)
from agent_platform.modules.audit.event import AuditEvent


def test_create_audit_event() -> None:
    event = AuditEvent(
        event_type=AuditEventType.AGENT_CREATED,
        category=AuditEventCategory.AGENT_REGISTRY,
        outcome=AuditEventOutcome.SUCCESS,
        actor_id=uuid4(),
        resource_type="agent",
        resource_id="code-review",
    )

    assert event.event_id is not None
    assert event.occurred_at.tzinfo is not None
    assert event.event_type == AuditEventType.AGENT_CREATED


def test_audit_event_is_immutable() -> None:
    event = AuditEvent(
        event_type=AuditEventType.USER_REGISTERED,
        category=AuditEventCategory.IDENTITY,
        outcome=AuditEventOutcome.SUCCESS,
    )

    with pytest.raises(AttributeError):
        event.actor_type = "system"  # type: ignore[misc]


def test_audit_event_requires_timezone_aware_timestamp() -> None:
    with pytest.raises(ValueError):
        AuditEvent(
            event_type=AuditEventType.USER_REGISTERED,
            category=AuditEventCategory.IDENTITY,
            outcome=AuditEventOutcome.SUCCESS,
            occurred_at=datetime(2026, 1, 1),
        )


def test_audit_event_rejects_empty_actor_type() -> None:
    with pytest.raises(ValueError):
        AuditEvent(
            event_type=AuditEventType.USER_REGISTERED,
            category=AuditEventCategory.IDENTITY,
            outcome=AuditEventOutcome.SUCCESS,
            actor_type=" ",
        )
