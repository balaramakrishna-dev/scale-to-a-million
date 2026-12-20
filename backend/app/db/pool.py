from typing import Annotated

import asyncpg
from fastapi import Depends, Request

from app.core.config import Settings


async def create_pool(settings: Settings) -> asyncpg.Pool:
    """Open a pool of reusable connections to PostgreSQL."""
    return await asyncpg.create_pool(
        dsn=settings.database_url,
        min_size=settings.db_pool_min_size,
        max_size=settings.db_pool_max_size,
        command_timeout=settings.db_command_timeout,
    )


def get_pool(request: Request) -> asyncpg.Pool:
    """FastAPI dependency: return the pool created at startup."""
    return request.app.state.pool


PoolDep = Annotated[asyncpg.Pool, Depends(get_pool)]