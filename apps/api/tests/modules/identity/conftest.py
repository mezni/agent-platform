"""Database fixtures for identity module tests."""

from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.infrastructure.database.session import get_session
from agent_platform.modules.identity.models import User, UserRole


@pytest.fixture
async def async_session() -> AsyncSession:
    """Get a database session for tests."""
    async for session in get_session():
        yield session
        break


@pytest.fixture
async def session_with_user(async_session: AsyncSession) -> AsyncSession:
    """Create a session with a test user."""
    user_id = uuid4()
    user = User(
        id=user_id,
        email=f"test_{user_id}@example.com",
        display_name="Test User",
    )
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)
    return async_session


@pytest.fixture
async def session_with_user_with_roles(
    async_session: AsyncSession,
) -> AsyncSession:
    """Create a session with a user and assigned roles."""
    user_id = uuid4()
    # Get the user we just created - need to query by ID
    result = await async_session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        user = User(
            id=user_id,
            email=f"test_{user_id}@example.com",
            display_name="Test User",
        )
        async_session.add(user)
        await async_session.commit()
        await async_session.refresh(user)

    # Assign a developer role
    user_role = UserRole(
        user_id=user.id,
        role="developer",
        assigned_by=None,
    )
    async_session.add(user_role)
    await async_session.commit()
    return async_session


@pytest.fixture
async def session_with_platform_admin(
    async_session: AsyncSession,
) -> AsyncSession:
    """Create a session with a platform admin user."""
    user_id = uuid4()
    user = User(
        id=user_id,
        email=f"admin_{user_id}@example.com",
        display_name="Platform Admin",
    )
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)

    # Assign platform_admin role
    user_role = UserRole(
        user_id=user.id,
        role="platform_admin",
        assigned_by=None,
    )
    async_session.add(user_role)
    await async_session.commit()
    return async_session


@pytest.fixture
async def session_with_two_admins(
    async_session: AsyncSession,
) -> AsyncSession:
    """Create a session with two platform admin users."""
    user1_id = uuid4()
    user1 = User(
        id=user1_id,
        email=f"admin1_{user1_id}@example.com",
        display_name="Admin One",
    )
    async_session.add(user1)

    user2_id = uuid4()
    user2 = User(
        id=user2_id,
        email=f"admin2_{user2_id}@example.com",
        display_name="Admin Two",
    )
    async_session.add(user2)

    # Assign platform_admin role to both users
    user1_role = UserRole(
        user_id=user1.id,
        role="platform_admin",
        assigned_by=None,
    )
    user2_role = UserRole(
        user_id=user2.id,
        role="platform_admin",
        assigned_by=None,
    )
    async_session.add(user1_role)
    async_session.add(user2_role)
    await async_session.commit()

    return async_session
