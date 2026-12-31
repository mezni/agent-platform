from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from agent_platform.modules.audit.enums import (
    AuditEventCategory,
    AuditEventOutcome,
    AuditEventType,
)
from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.repository import AuditRepository


@pytest.mark.asyncio
async def test_add_maps_domain_event_and_flushes() -> None:
    session = SimpleNamespace(add=lambda model: setattr(session, "added", model), flush=AsyncMock())
    event = AuditEvent(
        event_type=AuditEventType.USER_REGISTERED,
        category=AuditEventCategory.IDENTITY,
        outcome=AuditEventOutcome.SUCCESS,
        actor_id=uuid4(),
        metadata={"origin": "test"},
    )

    await AuditRepository(session).add(event)

    assert session.added.event_id == event.event_id
    assert session.added.event_metadata == {"origin": "test"}
    session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_list_by_actor_rejects_unbounded_limit() -> None:
    session = SimpleNamespace()
    repository = AuditRepository(session)

    with pytest.raises(ValueError, match="limit"):
        await repository.list_by_actor(uuid4(), limit=501)


@pytest.mark.asyncio
async def test_list_by_correlation_applies_limit() -> None:
    result = SimpleNamespace(all=lambda: [])
    session = SimpleNamespace(scalars=AsyncMock(return_value=result))
    correlation_id = uuid4()

    events = await AuditRepository(session).list_by_correlation(
        correlation_id,
        limit=25,
    )

    assert events == []
    statement = session.scalars.await_args.args[0]
    assert "LIMIT" in str(statement).upper()
