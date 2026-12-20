from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.api.deps import CurrentUser
from app.db.pool import PoolDep
from app.repositories import posts as posts_repo
from app.schemas.post import PostCreate, PostList, PostOut

router = APIRouter(prefix="/posts", tags=["posts"])

PostId = Annotated[int, Path(ge=1)]


def not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="post not found")


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_post(payload: PostCreate, current_user: CurrentUser, pool: PoolDep) -> PostOut:
    """Create a new post as the logged-in user."""
    row = await posts_repo.create_post(pool, current_user.id, current_user.name, payload.body)
    if row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="user no longer exists")
    return PostOut(**row)


@router.get("")
async def list_posts(
    pool: PoolDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PostList:
    """List posts, newest first. Public: no login needed."""
    rows = await posts_repo.list_posts(pool, limit, offset)
    return PostList(items=[PostOut(**row) for row in rows], limit=limit, offset=offset)


@router.get("/{post_id}")
async def get_post(post_id: PostId, pool: PoolDep) -> PostOut:
    """Get one post by id. Public: no login needed."""
    row = await posts_repo.get_post(pool, post_id)
    if row is None:
        raise not_found()
    return PostOut(**row)


@router.post("/{post_id}/like")
async def like_post(post_id: PostId, current_user: CurrentUser, pool: PoolDep) -> PostOut:
    """Like a post. Liking a post twice counts once."""
    row = await posts_repo.like_post(pool, current_user.id, post_id)
    if row is None:
        raise not_found()
    return PostOut(**row)


@router.delete("/{post_id}/like")
async def unlike_post(post_id: PostId, current_user: CurrentUser, pool: PoolDep) -> PostOut:
    """Remove your like from a post."""
    row = await posts_repo.unlike_post(pool, current_user.id, post_id)
    if row is None:
        raise not_found()
    return PostOut(**row)
