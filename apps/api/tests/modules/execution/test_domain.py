from uuid import uuid4

from agent_platform.modules.execution.domain import ExecutionTraceEvent
from agent_platform.modules.execution.enums import TraceEventType


def test_trace_event_has_identifier_and_utc_timestamp() -> None:
    event = ExecutionTraceEvent(uuid4(), TraceEventType.ACCEPTED, "accepted")
    assert event.event_id is not None
    assert event.occurred_at.tzinfo is not None
