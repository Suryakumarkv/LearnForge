"""Redis cache wrapper with graceful in-memory fallback when Redis is unavailable."""

import json
import time
from typing import Any, Dict, Optional, Tuple

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class CacheService:
    """Caches JSON-serializable payloads in Redis or an in-memory TTL store."""

    def __init__(self) -> None:
        self._memory: Dict[str, Tuple[str, float]] = {}
        self._client: Optional[Redis] = None
        self._redis_checked = False

    def _get_client(self) -> Optional[Redis]:
        if self._redis_checked:
            return self._client
        self._redis_checked = True
        settings = get_settings()
        try:
            client = Redis.from_url(
                settings.redis_url,
                socket_connect_timeout=0.5,
                socket_timeout=0.5,
                decode_responses=True,
            )
            client.ping()
            self._client = client
            logger.info("Connected to Redis cache")
        except RedisError:
            self._client = None
            logger.info("Redis unavailable; using in-memory cache fallback")
        return self._client

    def get_json(self, key: str) -> Optional[Any]:
        client = self._get_client()
        if client is not None:
            try:
                raw = client.get(key)
                return json.loads(raw) if raw else None
            except RedisError:
                pass
        entry = self._memory.get(key)
        if not entry:
            return None
        raw, expires_at = entry
        if expires_at < time.time():
            self._memory.pop(key, None)
            return None
        return json.loads(raw)

    def set_json(self, key: str, value: Any, ttl_seconds: int = 120) -> None:
        raw = json.dumps(value, default=str)
        client = self._get_client()
        if client is not None:
            try:
                client.setex(key, ttl_seconds, raw)
                return
            except RedisError:
                pass
        self._memory[key] = (raw, time.time() + ttl_seconds)

    def delete(self, key: str) -> None:
        client = self._get_client()
        if client is not None:
            try:
                client.delete(key)
            except RedisError:
                pass
        self._memory.pop(key, None)


cache = CacheService()
