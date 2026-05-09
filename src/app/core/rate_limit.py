import time
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from redis.asyncio import Redis

from app.core.security import get_current_api_key
from app.models.api_key import ApiKey
from app.services.redis_service import get_async_redis


async def check_rate_limit(redis: Redis, api_key_id: UUID, limit_per_minute: int) -> None:
    current_minute = int(time.time() // 60)
    redis_key = f"rate_limit:{api_key_id}:{current_minute}"
    count = await redis.incr(redis_key)
    if count == 1:
        await redis.expire(redis_key, 60)
    if count > limit_per_minute:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")


async def auth_and_rate_limit(
    api_key: Annotated[ApiKey, Depends(get_current_api_key)],
    redis: Annotated[Redis, Depends(get_async_redis)],
) -> ApiKey:
    await check_rate_limit(redis=redis, api_key_id=api_key.id, limit_per_minute=api_key.requests_per_minute)
    return api_key
