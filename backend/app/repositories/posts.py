"""All SQL for posts and likes lives here, so routes never contain SQL."""

from typing import Any

import asyncpg

# Every post query joins users to get the author's display name.
POST_SELECT = """
    SELECT p.id, p.author_id, u.name AS author, p.body, p.like_count, p.created_at
    FROM posts p
    JOIN users u ON u.id = p.author_id
"""


async def create_post(
    pool: asyncpg.Pool, author_id: int, author_name: str, body: str
) -> dict[str, Any] | None:
    """Insert a post and return it, or None if the author no longer exists.

    The author's name comes from the access token, so no extra query is needed.
    """
    try:
        row = await pool.fetchrow(
            """
            INSERT INTO posts (author_id, body)
            VALUES ($1, $2)
            RETURNING id, author_id, body, like_count, created_at
            """,
            author_id,
            body,
        )
    except asyncpg.ForeignKeyViolationError:
        return None
    return {**dict(row), "author": author_name}


async def list_posts(pool: asyncpg.Pool, limit: int, offset: int) -> list[dict[str, Any]]:
    """Return the newest posts first.

    Phase 1 baseline: OFFSET pagination and no index on created_at.
    Both get slow on a big table; fixing them is Phase 2.
    """
    rows = await pool.fetch(
        f"""
        {POST_SELECT}
        ORDER BY p.created_at DESC, p.id DESC
        LIMIT $1 OFFSET $2
        """,
        limit,
        offset,
    )
    return [dict(row) for row in rows]


async def get_post(pool: asyncpg.Pool, post_id: int) -> dict[str, Any] | None:
    """Return one post, or None if it does not exist."""
    row = await pool.fetchrow(f"{POST_SELECT} WHERE p.id = $1", post_id)
    return dict(row) if row else None


async def like_post(pool: asyncpg.Pool, user_id: int, post_id: int) -> dict[str, Any] | None:
    """Like a post once per user. Liking again changes nothing.

    Returns the updated post, or None if the post does not exist.
    The likes row and the like_count change happen in one transaction,
    so the count can never drift away from the real number of likes.
    """
    async with pool.acquire() as connection, connection.transaction():
        try:
            inserted = await connection.fetchval(
                """
                INSERT INTO likes (user_id, post_id)
                VALUES ($1, $2)
                ON CONFLICT DO NOTHING
                RETURNING 1
                """,
                user_id,
                post_id,
            )
        except asyncpg.ForeignKeyViolationError:
            return None  # the post does not exist

        if inserted:
            await connection.execute(
                "UPDATE posts SET like_count = like_count + 1 WHERE id = $1",
                post_id,
            )

        row = await connection.fetchrow(f"{POST_SELECT} WHERE p.id = $1", post_id)
        return dict(row) if row else None


async def unlike_post(pool: asyncpg.Pool, user_id: int, post_id: int) -> dict[str, Any] | None:
    """Remove a user's like. Unliking a post you never liked changes nothing."""
    async with pool.acquire() as connection, connection.transaction():
        deleted = await connection.fetchval(
            "DELETE FROM likes WHERE user_id = $1 AND post_id = $2 RETURNING 1",
            user_id,
            post_id,
        )
        if deleted:
            await connection.execute(
                "UPDATE posts SET like_count = like_count - 1 WHERE id = $1",
                post_id,
            )

        row = await connection.fetchrow(f"{POST_SELECT} WHERE p.id = $1", post_id)
        return dict(row) if row else None
