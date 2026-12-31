import pytest

from agent_platform.modules.identity.permissions import ROLE_PERMISSIONS


@pytest.mark.parametrize(
    ("role", "permission", "expected"),
    [
        ("developer", "agent:discover", True),
        ("developer", "agent:publish", False),
        ("agent_publisher", "agent:publish", True),
        ("agent_publisher", "agent:archive", False),
        ("platform_admin", "agent:archive", True),
        ("auditor", "audit:read", True),
        ("auditor", "agent:publish", False),
        ("unknown", "agent:read", False),
    ],
)
def test_role_permissions(role, permission, expected):
    assert (permission in ROLE_PERMISSIONS.get(role, set())) is expected
