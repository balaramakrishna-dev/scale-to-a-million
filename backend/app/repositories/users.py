"""SQL for the users table."""

from typing import Any

import asyncpg

USER_COLUMNS = "id, email, name, created_at"


async def create_user(
    pool: asyncpg.Pool, email: str, name: str, password_hash: str
) -> dict[str, Any] | None:
    """Insert a user. Returns None if the email is already taken."""
    try:
        row = await pool.fetchrow(
            f"""
            INSERT INTO users (email, name, password_hash)
            VALUES ($1, $2, $3)
            RETURNING {USER_COLUMNS}
            """,
            email,
            name,
            password_hash,
        )
    except asyncpg.UniqueViolationError:
        return None
    return dict(row)


async def get_user_for_login(pool: asyncpg.Pool, email: str) -> dict[str, Any] | None:
    """Return the user including password_hash. Only the login code should use this."""
    row = await pool.fetchrow(
        f"SELECT {USER_COLUMNS}, password_hash FROM users WHERE email = $1",
        email,
    )
    return dict(row) if row else None


async def get_user(pool: asyncpg.Pool, user_id: int) -> dict[str, Any] | None:
    row = await pool.fetchrow(f"SELECT {USER_COLUMNS} FROM users WHERE id = $1", user_id)
    return dict(row) if row else None
