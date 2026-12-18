"""Redis cache & distributed lock wrapper supporting Upstash TLS (rediss://) and in-memory fallback."""

import json
import time
from typing import Any, Dict, Optional, Tuple

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class CacheService:
    """Caches JSON payloads and manages short-lived locks in Redis or in-memory TTL store."""

    def __init__(self) -> None:
        self._memory: Dict[str, Tuple[str, float]] = {}
        self._counters: Dict[str, Tuple[int, float]] = {}
        self._client: Optional[Redis] = None
        self._redis_checked = False

    def _get_client(self, force_recheck: bool = False) -> Optional[Redis]:
        if self._redis_checked and not force_recheck:
            return self._client
        self._redis_checked = True
        settings = get_settings()
        url = settings.redis_url.strip()
        if not url:
            self._client = None
            return None
        try:
            kwargs: Dict[str, Any] = {
                "socket_connect_timeout": 1.5,
                "socket_timeout": 1.5,
                "decode_responses": True,
                "health_check_interval": 30,
            }
            if url.startswith("rediss://"):
                kwargs["ssl_cert_reqs"] = "required"
            client = Redis.from_url(url, **kwargs)
            client.ping()
            self._client = client
            logger.info("Connected to Redis cache")
        except RedisError:
            self._client = None
            logger.info("Redis unavailable; using in-memory cache fallback")
        return self._client

    def ping(self) -> Tuple[bool, str]:
        """Return Redis connectivity status ('redis', 'memory-fallback', or 'error')."""
        settings = get_settings()
        if not settings.redis_url.strip():
            return False, "unconfigured"
        client = self._get_client(force_recheck=self._client is None)
        if client is None:
            return False, "unavailable"
        try:
            client.ping()
            return True, "connected"
        except RedisError:
            self._client = None
            self._redis_checked = False
            return False, "disconnected"

    def incr_with_window(self, key: str, window_seconds: int = 60) -> int:
        """Atomically increment a sliding/fixed window counter."""
        client = self._get_client()
        if client is not None:
            try:
                pipe = client.pipeline()
                pipe.incr(key)
                pipe.expire(key, window_seconds, nx=True)
                res = pipe.execute()
                return int(res[0])
            except RedisError:
                pass
        now = time.time()
        count, expires_at = self._counters.get(key, (0, now + window_seconds))
        if expires_at <= now:
            count = 0
            expires_at = now + window_seconds
        count += 1
        self._counters[key] = (count, expires_at)
        return count

    def acquire_lock(self, key: str, ttl_seconds: int = 55) -> bool:
        """Best-effort distributed lock to avoid duplicate background task runs."""
        client = self._get_client()
        if client is not None:
            try:
                return bool(client.set(key, "1", nx=True, ex=ttl_seconds))
            except RedisError:
                pass
        now = time.time()
        existing = self._memory.get(key)
        if existing and existing[1] > now:
            return False
        self._memory[key] = ("1", now + ttl_seconds)
        return True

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
