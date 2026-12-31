from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.identity.models import ApiKey, User, UserCredential, UserRole
from agent_platform.modules.identity.security import (
    create_access_token,
    generate_api_key,
    hash_api_key,
    hash_password,
    verify_password,
)


async def register(
    session: AsyncSession, email: str, display_name: str, password: str
) -> tuple[User, str]:
    normalized = email.lower().strip()
    if await session.scalar(select(User).where(User.email == normalized)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=normalized, display_name=display_name.strip())
    user.credential = UserCredential(password_hash=hash_password(password))
    session.add(user)
    # SQLAlchemy applies the UUID default during flush; flush before using user.id.
    await session.flush()
    session.add(
        UserRole(
            user_id=user.id,
            role="developer",
            assigned_by=None,
        )
    )
    await session.commit()
    await session.refresh(user)
    return user, create_access_token(user.id)


async def authenticate(session: AsyncSession, email: str, password: str) -> tuple[User, str]:
    user = await session.scalar(select(User).where(User.email == email.lower().strip()))
    if (
        not user
        or not user.is_active
        or not user.credential
        or not verify_password(password, user.credential.password_hash)
    ):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return user, create_access_token(user.id)


async def create_key(session: AsyncSession, user: User, name: str) -> tuple[ApiKey, str]:
    raw_key = generate_api_key()
    key = ApiKey(user_id=user.id, name=name, prefix=raw_key[:16], key_hash=hash_api_key(raw_key))
    session.add(key)
    await session.commit()
    await session.refresh(key)
    return key, raw_key


async def revoke_key(session: AsyncSession, user_id: UUID, key_id: UUID) -> None:
    key = await session.scalar(select(ApiKey).where(ApiKey.id == key_id, ApiKey.user_id == user_id))
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    key.revoked_at = datetime.now(UTC)
    await session.commit()


async def verify_key(session: AsyncSession, raw_key: str) -> User | None:
    key_hash = hash_api_key(raw_key)
    key = await session.scalar(select(ApiKey).where(ApiKey.key_hash == key_hash))
    now = datetime.now(UTC)
    if not key or key.revoked_at or (key.expires_at and key.expires_at <= now):
        return None
    user = await session.get(User, key.user_id)
    if not user or not user.is_active:
        return None
    key.last_used_at = now
    await session.commit()
    return user
