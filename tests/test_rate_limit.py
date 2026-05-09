from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.core.rate_limit import check_rate_limit


class FakeRedis:
    def __init__(self) -> None:
        self.counts: dict[str, int] = {}
        self.expirations: dict[str, int] = {}

    async def incr(self, key: str) -> int:
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key]

    async def expire(self, key: str, ttl: int) -> None:
        self.expirations[key] = ttl


@pytest.mark.asyncio
async def test_check_rate_limit_allows_requests_under_limit() -> None:
    redis = FakeRedis()

    await check_rate_limit(redis=redis, api_key_id=uuid4(), limit_per_minute=2)

    assert list(redis.expirations.values()) == [60]


@pytest.mark.asyncio
async def test_check_rate_limit_blocks_requests_over_limit() -> None:
    redis = FakeRedis()
    api_key_id = uuid4()

    await check_rate_limit(redis=redis, api_key_id=api_key_id, limit_per_minute=1)

    with pytest.raises(HTTPException) as exc_info:
        await check_rate_limit(redis=redis, api_key_id=api_key_id, limit_per_minute=1)

    assert exc_info.value.status_code == 429
