from collections.abc import Callable
from typing import Annotated

from agent_platform.core.database import get_db_session
from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.identity.dependencies import CurrentUser
from agent_platform.modules.identity.models import UserRole

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "developer": {
        "agent:discover",
        "agent:read",
    },
    "agent_publisher": {
        "agent:discover",
        "agent:read",
        "agent:publish",
        "agent:deprecate",
    },
    "platform_admin": {
        "agent:discover",
        "agent:read",
        "agent:publish",
        "agent:deprecate",
        "agent:archive",
        "identity:roles:read",
        "identity:roles:assign",
        "identity:roles:revoke",
    },
    "auditor": {
        "agent:discover",
        "agent:read",
        "audit:read",
    },
}


async def get_user_roles(
    session: AsyncSession,
    user_id,
) -> set[str]:
    result = await session.scalars(select(UserRole.role).where(UserRole.user_id == user_id))
    return set(result.all())


def require_permission(permission: str) -> Callable:
    async def dependency(
        current_user: CurrentUser,
        session: Annotated[AsyncSession, Depends(get_db_session)],
    ) -> None:
        roles = await get_user_roles(session, current_user.id)

        granted = any(permission in ROLE_PERMISSIONS.get(role, set()) for role in roles)

        if not granted:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permission: {permission}",
            )

    return dependency
