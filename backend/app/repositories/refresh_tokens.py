"""SQL for the refresh_tokens table. Only token hashes are stored, never tokens."""

from datetime import datetime

import asyncpg


async def store(pool: asyncpg.Pool, user_id: int, token_hash: str, expires_at: datetime) -> None:
    await pool.execute(
        """
        INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
        VALUES ($1, $2, $3)
        """,
        user_id,
        token_hash,
        expires_at,
    )


async def consume(pool: asyncpg.Pool, token_hash: str) -> int | None:
    """Revoke a valid refresh token and return its user_id, or None if invalid.

    Done in one UPDATE, so if two requests use the same token at the same
    moment, only one of them succeeds (each token works exactly once).
    """
    return await pool.fetchval(
        """
        UPDATE refresh_tokens
        SET revoked_at = now()
        WHERE token_hash = $1
          AND revoked_at IS NULL
          AND expires_at > now()
        RETURNING user_id
        """,
        token_hash,
    )


async def revoke(pool: asyncpg.Pool, token_hash: str) -> None:
    await pool.execute(
        "UPDATE refresh_tokens SET revoked_at = now() WHERE token_hash = $1 AND revoked_at IS NULL",
        token_hash,
    )
