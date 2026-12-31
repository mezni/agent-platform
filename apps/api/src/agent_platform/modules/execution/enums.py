from enum import StrEnum


class ExecutionStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TraceEventType(StrEnum):
    ACCEPTED = "accepted"
    STARTED = "started"
    INPUT_VALIDATED = "input_validated"
    RUNTIME_STARTED = "runtime_started"
    RUNTIME_COMPLETED = "runtime_completed"
    COMPLETED = "completed"
    FAILED = "failed"
