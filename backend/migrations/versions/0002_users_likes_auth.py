"""users, likes and refresh tokens; posts now belong to a user

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-20
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE users (
            id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            email          VARCHAR(254) NOT NULL UNIQUE,
            name           VARCHAR(50)  NOT NULL,
            password_hash  TEXT         NOT NULL,
            created_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
        )
        """
    )

    # Every post now needs an author_id, so existing posts (test data only)
    # are removed. The display name comes from users.name from now on.
    op.execute("DELETE FROM posts")
    op.execute("ALTER TABLE posts DROP COLUMN author")
    op.execute(
        """
        ALTER TABLE posts
        ADD COLUMN author_id BIGINT NOT NULL REFERENCES users (id) ON DELETE CASCADE
        """
    )

    # One row per (user, post): the primary key stops a user liking a post twice.
    # posts.like_count stays as a cached total, so the feed never has to COUNT(*) likes.
    op.execute(
        """
        CREATE TABLE likes (
            user_id     BIGINT      NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            post_id     BIGINT      NOT NULL REFERENCES posts (id) ON DELETE CASCADE,
            created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
            PRIMARY KEY (user_id, post_id)
        )
        """
    )

    # We store only a SHA-256 hash of each refresh token, never the token itself,
    # so a leaked database cannot be used to log in as anyone.
    op.execute(
        """
        CREATE TABLE refresh_tokens (
            id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            user_id     BIGINT      NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            token_hash  CHAR(64)    NOT NULL UNIQUE,
            expires_at  TIMESTAMPTZ NOT NULL,
            revoked_at  TIMESTAMPTZ,
            created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE refresh_tokens")
    op.execute("DROP TABLE likes")
    op.execute("DELETE FROM posts")
    op.execute("ALTER TABLE posts DROP COLUMN author_id")
    op.execute("ALTER TABLE posts ADD COLUMN author VARCHAR(50) NOT NULL")
    op.execute("DROP TABLE users")
