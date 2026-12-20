from datetime import datetime

from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    """Request body for creating a post. The author comes from the access token."""

    body: str = Field(min_length=1, max_length=500)


class PostOut(BaseModel):
    """A post as returned by the API."""

    id: int
    author_id: int
    author: str  # the author's display name
    body: str
    like_count: int
    created_at: datetime


class PostList(BaseModel):
    """One page of posts."""

    items: list[PostOut]
    limit: int
    offset: int
