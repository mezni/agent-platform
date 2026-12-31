from collections.abc import Callable, Iterable

from fastapi import Depends, HTTPException, status
from sqlalchemy import select

from agent_platform.modules.identity.models import UserRole
from agent_platform.modules.identity.roles import ROLE_PERMISSIONS, Permission, Role


def get_user_permissions(roles: Iterable[str]) -> frozenset[Permission]:
    permissions: set[Permission] = set()
    for role_value in roles:
        try:
            role = Role(role_value)
        except ValueError:
            continue
        permissions.update(ROLE_PERMISSIONS[role])
    return frozenset(permissions)


def has_permission(roles: Iterable[str], required_permission: Permission) -> bool:
    return required_permission in get_user_permissions(roles)


def has_all_permissions(
    roles: Iterable[str], required_permissions: Iterable[Permission]
) -> bool:
    permissions = get_user_permissions(roles)
    return all(permission in permissions for permission in required_permissions)


def has_any_permission(
    roles: Iterable[str], required_permissions: Iterable[Permission]
) -> bool:
    permissions = get_user_permissions(roles)
    return any(permission in permissions for permission in required_permissions)


def require_permission(permission: Permission | str) -> Callable[..., None]:
    """Build a FastAPI dependency that checks the current user's database roles."""
    required = Permission(permission)

    # Import lazily so the pure permission resolver remains independent of the
    # database engine during unit-test collection and non-HTTP use.
    from typing import Annotated

    from fastapi import Depends
    from sqlalchemy.ext.asyncio import AsyncSession

    from agent_platform.infrastructure.database.session import get_session
    from agent_platform.modules.identity.dependencies import current_user
    from agent_platform.modules.identity.models import User

    async def permission_dependency(
        user: Annotated[User, Depends(current_user)],
        session: Annotated[AsyncSession, Depends(get_session)],
    ) -> None:
        result = await session.scalars(
            select(UserRole.role).where(UserRole.user_id == user.id)
        )
        if not has_permission(list(result.all()), required):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

    return permission_dependency
