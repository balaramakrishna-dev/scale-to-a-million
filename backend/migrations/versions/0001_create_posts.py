"""create posts table

Revision ID: 0001
Revises:
Create Date: 2026-12-18
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Phase 1 baseline: only the primary key is indexed.
    # The index on created_at is added in Phase 2, so you can measure the difference.
    op.execute(
        """
        CREATE TABLE posts (
            id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            author      VARCHAR(50)  NOT NULL,
            body        TEXT         NOT NULL CHECK (char_length(body) BETWEEN 1 AND 500),
            like_count  INTEGER      NOT NULL DEFAULT 0 CHECK (like_count >= 0),
            created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
        )
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE posts")
