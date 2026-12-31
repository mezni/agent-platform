from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.identity.models import User, UserRole
from agent_platform.modules.identity.roles import Role


class RoleServiceError(Exception):
    """Base exception for role management."""


class UserNotFoundError(RoleServiceError):
    pass


class InvalidRoleError(RoleServiceError):
    pass


class RoleNotAssignedError(RoleServiceError):
    pass


class LastPlatformAdminError(RoleServiceError):
    pass


class RoleService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_roles(self, user_id: UUID) -> list[str]:
        user = await self.session.get(User, user_id)

        if user is None:
            raise UserNotFoundError("User not found")

        result = await self.session.scalars(
            select(UserRole.role).where(UserRole.user_id == user_id).order_by(UserRole.role)
        )

        return list(result.all())

    async def assign_role(
        self,
        user_id: UUID,
        role: str,
        assigned_by: UUID | None = None,
    ) -> None:
        self._validate_role(role)

        user = await self.session.get(User, user_id)

        if user is None:
            raise UserNotFoundError("User not found")

        if assigned_by is not None:
            actor = await self.session.get(User, assigned_by)
            if actor is None:
                raise UserNotFoundError("Assigning user not found")

        existing = await self.session.get(
            UserRole,
            (user_id, role),
        )

        if existing is not None:
            return

        self.session.add(
            UserRole(
                user_id=user_id,
                role=role,
                assigned_by=assigned_by,
            )
        )

        await self.session.flush()

    async def revoke_role(
        self,
        user_id: UUID,
        role: str,
    ) -> None:
        self._validate_role(role)

        user = await self.session.get(User, user_id)

        if user is None:
            raise UserNotFoundError("User not found")

        existing = await self.session.get(
            UserRole,
            (user_id, role),
        )

        if existing is None:
            raise RoleNotAssignedError(f"Role '{role}' is not assigned to this user")

        if role == Role.PLATFORM_ADMIN.value:
            await self._ensure_another_platform_admin(user_id)

        await self.session.delete(existing)
        await self.session.flush()

    async def _ensure_another_platform_admin(
        self,
        excluded_user_id: UUID,
    ) -> None:
        result = await self.session.scalar(
            select(func.count())
            .select_from(UserRole)
            .join(User, User.id == UserRole.user_id)
            .where(
                UserRole.role == Role.PLATFORM_ADMIN.value,
                UserRole.user_id != excluded_user_id,
                User.is_active.is_(True),
            )
        )

        if not result:
            raise LastPlatformAdminError("Cannot revoke the last active platform administrator")

    @staticmethod
    def _validate_role(role: str) -> None:
        try:
            Role(role)
        except ValueError as exc:
            raise InvalidRoleError(f"Unsupported role: {role}") from exc
