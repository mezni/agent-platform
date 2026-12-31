import pytest

from agent_platform.modules.execution.runtime import DemoRuntime


@pytest.mark.asyncio
async def test_demo_runtime_returns_safe_execution_summary() -> None:
    result = await DemoRuntime().invoke(
        agent_slug="code-review",
        version="1.0.0",
        input_data={"repository": "demo", "token": "not-persisted"},
    )
    assert result.output == {"accepted": True, "input_fields": ["repository", "token"]}
    assert "code-review@1.0.0" in result.summary
