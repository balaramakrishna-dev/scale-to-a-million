from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.db.pool import PoolDep
from app.repositories import users as users_repo
from app.schemas.user import UserOut

router = APIRouter(tags=["users"])


@router.get("/me")
async def read_me(current_user: CurrentUser, pool: PoolDep) -> UserOut:
    """The logged-in user's profile.

    This route does query the database, because it returns more than the token
    holds (email, created_at). Most routes only need the id, and skip the query.
    """
    user = await users_repo.get_user(pool, current_user.id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")
    return UserOut(**user)
