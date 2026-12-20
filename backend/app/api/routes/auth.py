from datetime import UTC, datetime, timedelta
from typing import Any

import asyncpg
from fastapi import APIRouter, HTTPException, status

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    verify_password,
)
from app.db.pool import PoolDep
from app.repositories import refresh_tokens as tokens_repo
from app.repositories import users as users_repo
from app.schemas.auth import LoginRequest, RefreshRequest, TokenResponse
from app.schemas.user import UserCreate, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


async def issue_tokens(pool: asyncpg.Pool, user: dict[str, Any]) -> TokenResponse:
    """Create a new access token and refresh token for a user."""
    settings = get_settings()
    refresh_token = new_refresh_token()
    expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_days)
    await tokens_repo.store(pool, user["id"], hash_refresh_token(refresh_token), expires_at)

    return TokenResponse(
        access_token=create_access_token(user["id"], user["name"], settings),
        refresh_token=refresh_token,
        expires_in=settings.access_token_minutes * 60,
        user=UserOut(**{key: user[key] for key in UserOut.model_fields}),
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, pool: PoolDep) -> TokenResponse:
    """Create an account and log in straight away."""
    password_hash = await hash_password(payload.password)
    user = await users_repo.create_user(
        pool, payload.email.lower(), payload.name.strip(), password_hash
    )
    if user is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already registered")
    return await issue_tokens(pool, user)


@router.post("/login")
async def login(payload: LoginRequest, pool: PoolDep) -> TokenResponse:
    """Check email and password, then return tokens. The only place passwords are checked."""
    user = await users_repo.get_user_for_login(pool, payload.email.lower())
    password_hash = user["password_hash"] if user else None

    # Same error for "no such email" and "wrong password", so attackers
    # cannot use this endpoint to find out which emails are registered.
    if not await verify_password(payload.password, password_hash) or user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid email or password"
        )
    return await issue_tokens(pool, user)


@router.post("/refresh")
async def refresh(payload: RefreshRequest, pool: PoolDep) -> TokenResponse:
    """Swap a refresh token for a new pair. Each refresh token works only once."""
    user_id = await tokens_repo.consume(pool, hash_refresh_token(payload.refresh_token))
    user = await users_repo.get_user(pool, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or expired refresh token"
        )
    return await issue_tokens(pool, user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: RefreshRequest, pool: PoolDep) -> None:
    """Revoke a refresh token. The access token still works until it expires (max 15 min)."""
    await tokens_repo.revoke(pool, hash_refresh_token(payload.refresh_token))
