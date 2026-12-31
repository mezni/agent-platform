from enum import StrEnum


class AgentStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class RuntimeType(StrEnum):
    PYTHON = "python"


class HookEvent(StrEnum):
    BEFORE_INVOKE = "before_invoke"
    AFTER_INVOKE = "after_invoke"
    ON_SUCCESS = "on_success"
    ON_FAILURE = "on_failure"
