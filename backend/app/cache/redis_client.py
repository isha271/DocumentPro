"""Redis cache client with automatic in-memory TTL fallback for local development."""

import json
import time
from typing import Any
import redis
from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


class CacheClient:
    """Unified cache interface backed by Redis when available, or in-memory TTL store."""

    def __init__(self) -> None:
        self._memory_store: dict[str, tuple[float, str]] = {}
        self._redis: redis.Redis | None = None
        self.backend_name: str = "memory"
        self._connect_redis()

    def _connect_redis(self) -> None:
        try:
            client = redis.Redis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=0.5,
                socket_timeout=0.5,
            )
            client.ping()
            self._redis = client
            self.backend_name = "redis"
            logger.info("Connected to Redis cache at %s", settings.REDIS_URL)
        except Exception:
            self._redis = None
            self.backend_name = "memory_ttl_fallback"
            logger.info("Redis unavailable; using in-memory TTL cache fallback.")

    def get(self, key: str) -> Any | None:
        """Retrieve JSON-serialized value by key."""
        if self._redis is not None:
            try:
                val = self._redis.get(key)
                return json.loads(val) if val else None
            except Exception:
                pass

        entry = self._memory_store.get(key)
        if not entry:
            return None
        expires_at, raw = entry
        if time.time() > expires_at:
            self._memory_store.pop(key, None)
            return None
        return json.loads(raw)

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Store JSON-serializable value with TTL in seconds."""
        ttl_seconds = ttl or settings.CACHE_TTL_SECONDS
        serialized = json.dumps(value, default=str)

        if self._redis is not None:
            try:
                self._redis.setex(key, ttl_seconds, serialized)
                return
            except Exception:
                pass

        self._memory_store[key] = (time.time() + ttl_seconds, serialized)

    def delete(self, key: str) -> None:
        """Remove key from cache."""
        if self._redis is not None:
            try:
                self._redis.delete(key)
            except Exception:
                pass
        self._memory_store.pop(key, None)

    def exists(self, key: str) -> bool:
        """Check whether key exists and is not expired."""
        return self.get(key) is not None

    def health(self) -> dict[str, str]:
        """Return cache backend status."""
        return {"status": "ok", "backend": self.backend_name}


cache_client = CacheClient()
