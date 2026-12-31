from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.identity.models import User, UserRole

VALID_ROLES = {
    "developer",
    "agent_publisher",
    "platform_admin",
    "auditor",
}


class RoleNotFoundError(Exception):
    pass


class InvalidRoleError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


class UserRoleService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_roles(self, user_id: UUID) -> list[str]:
        result = await self.session.scalars(
            select(UserRole.role).where(UserRole.user_id == user_id)
        )
        return sorted(result.all())

    async def assign_role(
        self,
        user_id: UUID,
        role: str,
        assigned_by: UUID,
    ) -> list[str]:
        if role not in VALID_ROLES:
            raise InvalidRoleError(f"Unknown role: {role}")

        user = await self.session.get(User, user_id)
        if user is None:
            raise UserNotFoundError("User not found")

        existing = await self.session.get(UserRole, (user_id, role))
        if existing is None:
            self.session.add(
                UserRole(
                    user_id=user_id,
                    role=role,
                    assigned_by=assigned_by,
                )
            )

        await self.session.commit()
        return await self.list_roles(user_id)

    async def revoke_role(
        self,
        user_id: UUID,
        role: str,
    ) -> list[str]:
        if role not in VALID_ROLES:
            raise InvalidRoleError(f"Unknown role: {role}")

        await self.session.execute(
            delete(UserRole).where(
                UserRole.user_id == user_id,
                UserRole.role == role,
            )
        )
        await self.session.commit()
        return await self.list_roles(user_id)
