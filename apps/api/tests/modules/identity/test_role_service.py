from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from agent_platform.modules.identity.role_service import (
    InvalidRoleError,
    RoleService,
)
from agent_platform.modules.identity.roles import Role


def test_role_validation_accepts_known_roles() -> None:
    for role in Role:
        RoleService._validate_role(role.value)


def test_role_validation_rejects_unknown_role() -> None:
    with pytest.raises(InvalidRoleError):
        RoleService._validate_role("superuser")


@pytest.mark.asyncio
async def test_assign_role_flushes_and_returns_current_roles() -> None:
    user_id = uuid4()
    session = SimpleNamespace(
        get=AsyncMock(side_effect=[SimpleNamespace(is_active=True), None]),
        add=lambda value: None,
        flush=AsyncMock(),
        scalars=AsyncMock(return_value=SimpleNamespace(all=lambda: ["developer"])),
        bind=None,
    )

    result = await RoleService(session).assign_role(
        user_id=user_id,
        role=Role.DEVELOPER.value,
    )

    assert result == ["developer"]
    session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_assign_role_is_idempotent_when_role_exists() -> None:
    user_id = uuid4()
    existing_role = SimpleNamespace(role="developer")
    session = SimpleNamespace(
        get=AsyncMock(side_effect=[SimpleNamespace(is_active=True), existing_role]),
        add=lambda value: pytest.fail("existing role must not be added again"),
        flush=AsyncMock(),
        scalars=AsyncMock(return_value=SimpleNamespace(all=lambda: ["developer"])),
        bind=None,
    )

    result = await RoleService(session).assign_role(user_id, "developer")

    assert result == ["developer"]
    session.flush.assert_not_awaited()
