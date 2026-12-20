"""All SQL for the posts table lives here, so routes never contain SQL."""

from typing import Any

import asyncpg

POST_COLUMNS = "id, author, body, like_count, created_at"


async def create_post(pool: asyncpg.Pool, author: str, body: str) -> dict[str, Any]:
    """Insert a post and return the new row."""
    row = await pool.fetchrow(
        f"""
        INSERT INTO posts (author, body)
        VALUES ($1, $2)
        RETURNING {POST_COLUMNS}
        """,
        author,
        body,
    )
    return dict(row)


async def list_posts(pool: asyncpg.Pool, limit: int, offset: int) -> list[dict[str, Any]]:
    """Return the newest posts first.

    Phase 1 baseline: OFFSET pagination and no index on created_at.
    Both get slow on a big table; fixing them is Phase 2.
    """
    rows = await pool.fetch(
        f"""
        SELECT {POST_COLUMNS}
        FROM posts
        ORDER BY created_at DESC, id DESC
        LIMIT $1 OFFSET $2
        """,
        limit,
        offset,
    )
    return [dict(row) for row in rows]


async def get_post(pool: asyncpg.Pool, post_id: int) -> dict[str, Any] | None:
    """Return one post, or None if it does not exist."""
    row = await pool.fetchrow(
        f"SELECT {POST_COLUMNS} FROM posts WHERE id = $1",
        post_id,
    )
    return dict(row) if row else None


async def like_post(pool: asyncpg.Pool, post_id: int) -> dict[str, Any] | None:
    """Add one like and return the updated post, or None if it does not exist.

    The increment happens inside Postgres (like_count + 1), so two requests
    at the same moment can never overwrite each other's like.
    """
    row = await pool.fetchrow(
        f"""
        UPDATE posts
        SET like_count = like_count + 1
        WHERE id = $1
        RETURNING {POST_COLUMNS}
        """,
        post_id,
    )
    return dict(row) if row else None
