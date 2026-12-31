from agent_platform.modules.audit.service import sanitize_metadata


def test_sanitize_metadata_redacts_common_secret_fields() -> None:
    result = sanitize_metadata({"api_key": "abc", "nested": {"password": "xyz", "safe": "ok"}})
    assert result == {"api_key": "[REDACTED]", "nested": {"password": "[REDACTED]", "safe": "ok"}}


def test_sanitize_metadata_limits_long_strings() -> None:
    result = sanitize_metadata({"description": "x" * 3000})
    assert len(result["description"]) == 2000
