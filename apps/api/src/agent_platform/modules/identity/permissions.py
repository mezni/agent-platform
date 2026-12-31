from collections.abc import Iterable

from agent_platform.modules.identity.roles import (
    ROLE_PERMISSIONS,
    Permission,
    Role,
)


def get_user_permissions(
    roles: Iterable[str],
) -> frozenset[Permission]:
    """
    Resolve all permissions granted by a user's roles.
    """
    permissions: set[Permission] = set()

    for role_value in roles:
        try:
            role = Role(role_value)
        except ValueError:
            # Unknown roles grant no permissions.
            continue

        permissions.update(ROLE_PERMISSIONS[role])

    return frozenset(permissions)


def has_permission(
    roles: Iterable[str],
    required_permission: Permission,
) -> bool:
    """
    Check whether at least one assigned role grants
    the required permission.
    """
    return required_permission in get_user_permissions(roles)


def has_all_permissions(
    roles: Iterable[str],
    required_permissions: Iterable[Permission],
) -> bool:
    permissions = get_user_permissions(roles)
    return all(permission in permissions for permission in required_permissions)


def has_any_permission(
    roles: Iterable[str],
    required_permissions: Iterable[Permission],
) -> bool:
    permissions = get_user_permissions(roles)
    return any(permission in permissions for permission in required_permissions)
