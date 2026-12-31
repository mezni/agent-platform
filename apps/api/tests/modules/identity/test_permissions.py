from agent_platform.modules.identity.permissions import (
    get_user_permissions,
    has_all_permissions,
    has_any_permission,
    has_permission,
)
from agent_platform.modules.identity.roles import (
    Permission,
    Role,
)


def test_developer_can_discover_agents():
    assert has_permission(
        [Role.DEVELOPER.value],
        Permission.AGENT_DISCOVER,
    )


def test_developer_cannot_publish_agents():
    assert not has_permission(
        [Role.DEVELOPER.value],
        Permission.AGENT_PUBLISH,
    )


def test_publisher_can_publish_agents():
    assert has_permission(
        [Role.AGENT_PUBLISHER.value],
        Permission.AGENT_PUBLISH,
    )


def test_auditor_can_read_audit_records():
    assert has_permission(
        [Role.AUDITOR.value],
        Permission.AUDIT_READ,
    )


def test_multiple_roles_combine_permissions():
    roles = [
        Role.DEVELOPER.value,
        Role.AGENT_PUBLISHER.value,
    ]

    permissions = get_user_permissions(roles)

    assert Permission.AGENT_DISCOVER in permissions
    assert Permission.AGENT_PUBLISH in permissions


def test_unknown_role_grants_no_permissions():
    assert not has_permission(
        ["unknown_role"],
        Permission.AGENT_PUBLISH,
    )


def test_has_all_permissions():
    assert has_all_permissions(
        [Role.PLATFORM_ADMIN.value],
        [
            Permission.AGENT_READ,
            Permission.AGENT_PUBLISH,
            Permission.AGENT_ARCHIVE,
        ],
    )


def test_has_any_permission():
    assert has_any_permission(
        [Role.AUDITOR.value],
        [
            Permission.AUDIT_READ,
            Permission.AGENT_ARCHIVE,
        ],
    )


def test_developer_can_execute_agents():
    assert has_permission([Role.DEVELOPER.value], Permission.AGENT_EXECUTE)


def test_auditor_cannot_execute_agents():
    assert not has_permission([Role.AUDITOR.value], Permission.AGENT_EXECUTE)
