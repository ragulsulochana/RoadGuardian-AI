from redis.asyncio import Redis

from backend.app.core.logging import log

_redis_client: Redis | None = None


async def initialize_redis(redis_url: str) -> Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = Redis.from_url(redis_url, decode_responses=True)
        await _redis_client.ping()
        log.info("redis_connected")
    return _redis_client


def get_redis_client() -> Redis | None:
    return _redis_client


async def close_redis_pool() -> None:
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
