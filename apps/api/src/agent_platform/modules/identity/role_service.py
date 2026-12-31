from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.identity.models import User, UserRole
from agent_platform.modules.identity.roles import Role


class RoleServiceError(Exception):
    """Base exception for role-management failures."""


class UserNotFoundError(RoleServiceError):
    """The target user or assigning user does not exist."""


class InvalidRoleError(RoleServiceError):
    """The requested role is not part of the platform role catalogue."""


class RoleNotAssignedError(RoleServiceError):
    """The requested role is not assigned to the target user."""


class LastPlatformAdminError(RoleServiceError):
    """The last active platform administrator cannot be demoted."""


class RoleService:
    """Manage user roles; the caller owns commit/rollback."""

    # Serialize role assignment/revocation across API workers.
    _ADMIN_ROLE_LOCK_ID = 8_731_041

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_user_roles(self, user_id: UUID) -> list[str]:
        if await self.session.get(User, user_id) is None:
            raise UserNotFoundError("User not found")
        return await self._list_roles_unchecked(user_id)

    async def _list_roles_unchecked(self, user_id: UUID) -> list[str]:
        result = await self.session.scalars(
            select(UserRole.role)
            .where(UserRole.user_id == user_id)
            .order_by(UserRole.role)
        )
        return list(result.all())

    async def assign_role(
        self,
        user_id: UUID,
        role: str,
        assigned_by: UUID | None = None,
    ) -> list[str]:
        self._validate_role(role)
        user = await self.session.get(User, user_id)
        if user is None:
            raise UserNotFoundError("User not found")
        if not user.is_active:
            raise UserNotFoundError("User is inactive")

        if assigned_by is not None:
            actor = await self.session.get(User, assigned_by)
            if actor is None or not actor.is_active:
                raise UserNotFoundError("Assigning user is unavailable")

        await self._lock_role_changes()

        existing = await self.session.get(UserRole, (user_id, role))
        if existing is None:
            self.session.add(
                UserRole(user_id=user_id, role=role, assigned_by=assigned_by)
            )
            await self.session.flush()

        return await self._list_roles_unchecked(user_id)

    async def revoke_role(self, user_id: UUID, role: str) -> list[str]:
        self._validate_role(role)
        user = await self.session.get(User, user_id)
        if user is None:
            raise UserNotFoundError("User not found")

        await self._lock_role_changes()

        existing = await self.session.get(UserRole, (user_id, role))
        if existing is None:
            raise RoleNotAssignedError(
                f"Role '{role}' is not assigned to this user"
            )

        if role == Role.PLATFORM_ADMIN.value:
            await self._ensure_another_active_platform_admin(user_id)

        await self.session.delete(existing)
        await self.session.flush()
        return await self._list_roles_unchecked(user_id)

    async def _lock_role_changes(self) -> None:
        # PostgreSQL transaction-scoped advisory lock. Other dialects are useful
        # for isolated unit tests, but production is PostgreSQL.
        if self.session.bind is not None and self.session.bind.dialect.name == "postgresql":
            await self.session.execute(
                select(func.pg_advisory_xact_lock(self._ADMIN_ROLE_LOCK_ID))
            )

    async def _ensure_another_active_platform_admin(self, excluded_user_id: UUID) -> None:
        count = await self.session.scalar(
            select(func.count())
            .select_from(UserRole)
            .join(User, User.id == UserRole.user_id)
            .where(
                UserRole.role == Role.PLATFORM_ADMIN.value,
                UserRole.user_id != excluded_user_id,
                User.is_active.is_(True),
            )
        )
        if not count:
            raise LastPlatformAdminError(
                "Cannot revoke the last active platform administrator"
            )

    @staticmethod
    def _validate_role(role: str) -> None:
        try:
            Role(role)
        except ValueError as exc:
            raise InvalidRoleError(f"Unsupported role: {role}") from exc
