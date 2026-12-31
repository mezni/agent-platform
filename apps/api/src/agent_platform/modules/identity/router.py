import secrets
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import select

from agent_platform.modules.audit.enums import AuditEventCategory, AuditEventOutcome, AuditEventType
from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.repository import AuditRepository
from agent_platform.modules.identity.dependencies import CurrentUser, SessionDep
from agent_platform.modules.identity.models import ApiKey, User
from agent_platform.modules.identity.permissions import require_permission
from agent_platform.modules.identity.role_service import (
    InvalidRoleError,
    LastPlatformAdminError,
    RoleNotAssignedError,
    RoleService,
    UserNotFoundError,
)
from agent_platform.modules.identity.roles import Permission
from agent_platform.modules.identity.schemas import (
    ApiKeyCreatedResponse,
    ApiKeyCreateRequest,
    ApiKeyResponse,
    AssignRoleRequest,
    LoginRequest,
    RegisterRequest,
    RoleResponse,
    TokenResponse,
    UserResponse,
    UserRolesResponse,
)
from agent_platform.modules.identity.service import (
    authenticate,
    create_key,
    register,
    revoke_key,
    verify_key,
)
from agent_platform.settings import get_settings

router = APIRouter(prefix="/identity", tags=["Identity"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register_user(payload: RegisterRequest, session: SessionDep) -> TokenResponse:
    user, token = await register(session, payload.email, payload.display_name, payload.password)
    await AuditRepository(session).add(
        AuditEvent(
            event_type=AuditEventType.USER_REGISTERED,
            category=AuditEventCategory.IDENTITY,
            outcome=AuditEventOutcome.SUCCESS,
            actor_id=user.id,
            resource_type="user",
            resource_id=str(user.id),
        )
    )
    await session.commit()
    return TokenResponse(access_token=token, user=user)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, session: SessionDep) -> TokenResponse:
    user, token = await authenticate(session, payload.email, payload.password)
    await AuditRepository(session).add(
        AuditEvent(
            event_type=AuditEventType.USER_LOGIN,
            category=AuditEventCategory.IDENTITY,
            outcome=AuditEventOutcome.SUCCESS,
            actor_id=user.id,
            resource_type="user",
            resource_id=str(user.id),
        )
    )
    await session.commit()
    return TokenResponse(access_token=token, user=user)


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser) -> User:
    return user


@router.get("/api-keys", response_model=list[ApiKeyResponse])
async def list_api_keys(user: CurrentUser, session: SessionDep) -> list[ApiKey]:
    result = await session.scalars(
        select(ApiKey).where(ApiKey.user_id == user.id).order_by(ApiKey.created_at.desc())
    )
    return list(result.all())


@router.post("/api-keys", response_model=ApiKeyCreatedResponse, status_code=201)
async def create_api_key(
    payload: ApiKeyCreateRequest, user: CurrentUser, session: SessionDep
) -> ApiKeyCreatedResponse:
    key, raw = await create_key(session, user, payload.name)
    return ApiKeyCreatedResponse(
        id=key.id, name=key.name, prefix=key.prefix, api_key=raw, created_at=key.created_at
    )


@router.delete("/api-keys/{key_id}", status_code=204)
async def delete_api_key(key_id: UUID, user: CurrentUser, session: SessionDep) -> None:
    await revoke_key(session, user.id, key_id)


@router.post("/internal/auth/verify-api-key")
async def verify_api_key(
    payload: dict[str, str],
    session: SessionDep,
    x_internal_secret: str | None = Header(default=None),
) -> dict[str, object]:
    expected = get_settings().internal_service_secret
    if not x_internal_secret or not secrets.compare_digest(x_internal_secret, expected):
        raise HTTPException(status_code=403, detail="Forbidden")
    user = await verify_key(session, payload.get("api_key", ""))
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return {"user_id": str(user.id), "email": user.email, "display_name": user.display_name}


@router.get(
    "/users/{user_id}/roles",
    response_model=UserRolesResponse,
    dependencies=[Depends(require_permission(Permission.IDENTITY_ROLES_READ))],
)
async def get_user_roles_endpoint(user_id: UUID, session: SessionDep) -> UserRolesResponse:
    try:
        roles = await RoleService(session).get_user_roles(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return UserRolesResponse(user_id=user_id, roles=roles)


@router.post(
    "/users/{user_id}/roles",
    response_model=RoleResponse,
    dependencies=[Depends(require_permission(Permission.IDENTITY_ROLES_ASSIGN))],
)
async def assign_user_role(
    user_id: UUID,
    payload: AssignRoleRequest,
    current_user: CurrentUser,
    session: SessionDep,
) -> RoleResponse:
    try:
        roles = await RoleService(session).assign_role(
            user_id=user_id,
            role=payload.role,
            assigned_by=current_user.id,
        )
        await session.commit()
        await AuditRepository(session).add(
            AuditEvent(
                event_type=AuditEventType.USER_ROLE_ASSIGNED,
                category=AuditEventCategory.IDENTITY,
                outcome=AuditEventOutcome.SUCCESS,
                actor_id=current_user.id,
                resource_type="user",
                resource_id=str(user_id),
                metadata={"role": payload.role},
            )
        )
        await session.commit()
    except InvalidRoleError as exc:
        await session.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except UserNotFoundError as exc:
        await session.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return RoleResponse(user_id=user_id, role=payload.role, roles=roles)


@router.delete(
    "/users/{user_id}/roles/{role}",
    response_model=UserRolesResponse,
    dependencies=[Depends(require_permission(Permission.IDENTITY_ROLES_REVOKE))],
)
async def revoke_user_role(
    user_id: UUID,
    role: str,
    current_user: CurrentUser,
    session: SessionDep,
) -> UserRolesResponse:
    try:
        roles = await RoleService(session).revoke_role(user_id, role)
        await session.commit()
        await AuditRepository(session).add(
            AuditEvent(
                event_type=AuditEventType.USER_ROLE_REVOKED,
                category=AuditEventCategory.IDENTITY,
                outcome=AuditEventOutcome.SUCCESS,
                actor_id=current_user.id,
                resource_type="user",
                resource_id=str(user_id),
                metadata={"role": role},
            )
        )
        await session.commit()
    except InvalidRoleError as exc:
        await session.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except UserNotFoundError as exc:
        await session.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RoleNotAssignedError as exc:
        await session.rollback()
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except LastPlatformAdminError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return UserRolesResponse(user_id=user_id, roles=roles)
