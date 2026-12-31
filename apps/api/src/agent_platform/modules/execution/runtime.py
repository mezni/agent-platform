from typing import Protocol

from agent_platform.modules.execution.domain import RuntimeResult


class AgentRuntime(Protocol):
    async def invoke(self, *, agent_slug: str, version: str, input_data: dict) -> RuntimeResult: ...


class DemoRuntime:
    """Safe deterministic adapter used for local integration demos.

    It deliberately does not import or execute the entrypoint from an agent YAML
    file. Dynamic Python execution requires a separately isolated runtime worker.
    """

    async def invoke(self, *, agent_slug: str, version: str, input_data: dict) -> RuntimeResult:
        return RuntimeResult(
            output={"accepted": True, "input_fields": sorted(input_data.keys())},
            summary=f"Demo execution of {agent_slug}@{version} completed.",
        )
