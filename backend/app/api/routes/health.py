import asyncpg
from fastapi import APIRouter, HTTPException, status

from app.db.pool import PoolDep

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(pool: PoolDep) -> dict[str, str]:
    """Report whether the API and its database are reachable."""
    try:
        async with pool.acquire() as connection:
            await connection.fetchval("SELECT 1")
    except (asyncpg.PostgresError, OSError, TimeoutError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="database unavailable",
        ) from exc

    return {"status": "ok", "database": "ok"}