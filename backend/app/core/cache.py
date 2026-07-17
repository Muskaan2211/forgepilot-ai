import json
from typing import Any

from app.config import settings

try:
    from redis.asyncio import Redis
except ImportError:  # Allows the zero-config demo to run before optional services are installed.
    Redis = None  # type: ignore[assignment,misc]

_client: Any | None = None
_fallback: dict[str, str] = {}


async def get_redis() -> Any | None:
    global _client
    if Redis is None:
        return None
    if _client is None:
        try:
            candidate = Redis.from_url(settings.redis_url, decode_responses=True)
            await candidate.ping()
            _client = candidate
        except Exception:
            return None
    return _client


async def cache_get(key: str) -> Any | None:
    client = await get_redis()
    raw = await client.get(key) if client else _fallback.get(key)
    return json.loads(raw) if raw else None


async def cache_set(key: str, value: Any, ttl: int = 600) -> None:
    raw = json.dumps(value)
    client = await get_redis()
    if client:
        await client.set(key, raw, ex=ttl)
    else:
        _fallback[key] = raw
