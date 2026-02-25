"""
TITAN MARKET INTELLIGENCE - Cache Manager
Three-layer cache: L1 (in-memory) → L2 (Redis) → L3 (Database)
"""

import json
import time
import logging
from typing import Any, Optional, Dict
from datetime import datetime, timezone, timedelta


class CacheManager:
    """
    Three-layer cache system.

    L1: In-memory (LRU) - fastest, limited size
    L2: Redis - fast, larger, shared across processes
    L3: PostgreSQL - permanent, slowest (for this class, use separately)
    """

    def __init__(self, redis_client=None):
        """
        Initialize cache manager.

        Args:
            redis_client: Optional Redis connection. If None, L2 is disabled.
        """
        self.redis = redis_client
        self._memory_cache: Dict[str, tuple[Any, datetime]] = {}
        self._memory_cache_max = 1000
        self._logger = logging.getLogger("cache_manager")

    async def get(
        self,
        key: str,
        max_age_seconds: int = 300,
    ) -> Optional[Any]:
        """
        Try L1, then L2, then return None (caller fetches fresh).
        """
        # L1: In-memory
        if key in self._memory_cache:
            value, cached_at = self._memory_cache[key]

            age = (datetime.now(timezone.utc) - cached_at).total_seconds()
            if age < max_age_seconds:
                self._logger.debug(f"Cache HIT (L1): {key}")
                return value
            else:
                # Expired from memory
                del self._memory_cache[key]

        # L2: Redis
        if self.redis:
            try:
                redis_value = await self.redis.get(key)
                if redis_value:
                    value = json.loads(redis_value)
                    # Promote to L1
                    self._set_memory(key, value)
                    self._logger.debug(f"Cache HIT (L2): {key}")
                    return value
            except Exception as e:
                self._logger.warning(f"Redis error for key {key}: {e}")

        # Cache miss
        self._logger.debug(f"Cache MISS: {key}")
        return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: int = 300,
    ) -> None:
        """
        Store in both L1 and L2.
        """
        # L1
        self._set_memory(key, value)

        # L2
        if self.redis:
            try:
                await self.redis.setex(
                    key,
                    ttl_seconds,
                    json.dumps(value, default=str),
                )
            except Exception as e:
                self._logger.error(f"Redis set error for key {key}: {e}")

    def _set_memory(self, key: str, value: Any) -> None:
        """Store in L1 memory cache with LRU eviction."""
        # Evict oldest if at capacity
        if len(self._memory_cache) >= self._memory_cache_max:
            # Find oldest key
            oldest_key = min(
                self._memory_cache,
                key=lambda k: self._memory_cache[k][1],
            )
            del self._memory_cache[oldest_key]

        self._memory_cache[key] = (value, datetime.now(timezone.utc))

    async def invalidate(self, pattern: str) -> None:
        """
        Invalidate all cache keys matching pattern.

        Args:
            pattern: Key pattern to match (supports * wildcard)
        """
        import fnmatch

        # L1: In-memory
        keys_to_delete = [
            k for k in self._memory_cache.keys()
            if fnmatch.fnmatch(k, pattern)
        ]
        for key in keys_to_delete:
            del self._memory_cache[key]

        self._logger.info(f"Invalidated {len(keys_to_delete)} L1 keys matching: {pattern}")

        # L2: Redis (requires key scan)
        if self.redis:
            try:
                async for key in self.redis.scan_iter(match=f"{pattern}*"):
                    await self.redis.delete(key)
            except Exception as e:
                self._logger.error(f"Redis invalidate error for pattern {pattern}: {e}")

    async def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics for monitoring."""
        return {
            "l1_size": len(self._memory_cache),
            "l1_capacity": self._memory_cache_max,
            "l2_connected": self.redis is not None,
        }


# Global cache manager singleton
_cache_manager: Optional[CacheManager] = None


def get_cache_manager(redis_client=None) -> CacheManager:
    """Get or create the global cache manager singleton."""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager(redis_client)
    return _cache_manager


def reset_cache_manager() -> None:
    """Reset the cache manager (mainly for testing)."""
    global _cache_manager
    _cache_manager = None
