import time
from typing import Any, Dict, Optional, Tuple
from collections import OrderedDict
from backend.app.core.config import settings
from backend.app.core.logging import logger


class ResearchCache:
    """
    In-memory LRU cache with TTL expiration.
    Caches search results and webpage extraction contents to prevent redundant requests.
    Designed for zero external dependencies, easily swappable with Redis in future phases.
    """

    def __init__(
        self,
        default_ttl_seconds: Optional[int] = None,
        max_entries: Optional[int] = None
    ):
        self.default_ttl = default_ttl_seconds or settings.CACHE_DEFAULT_TTL_SECONDS
        self.max_entries = max_entries or settings.CACHE_MAX_ENTRIES
        self._cache: OrderedDict[str, Tuple[Any, float]] = OrderedDict()
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Optional[Any]:
        """Retrieve cached value if not expired."""
        if key not in self._cache:
            self._misses += 1
            return None

        value, expire_at = self._cache[key]
        if time.time() > expire_at:
            # Expired
            del self._cache[key]
            self._misses += 1
            return None

        # Move to end (most recently used)
        self._cache.move_to_end(key)
        self._hits += 1
        return value

    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """Store value with specified or default TTL."""
        ttl = ttl_seconds if ttl_seconds is not None else self.default_ttl
        expire_at = time.time() + ttl

        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = (value, expire_at)

        # Evict oldest if exceeding capacity
        if len(self._cache) > self.max_entries:
            self._cache.popitem(last=False)

    def invalidate(self, key: str) -> bool:
        """Explicitly invalidate a key."""
        if key in self._cache:
            del self._cache[key]
            return True
        return False

    def clear(self) -> None:
        """Clear all cached entries."""
        self._cache.clear()
        self._hits = 0
        self._misses = 0

    def stats(self) -> Dict[str, Any]:
        """Return cache health and hit/miss metrics."""
        return {
            "entries_count": len(self._cache),
            "max_entries": self.max_entries,
            "default_ttl_seconds": self.default_ttl,
            "hits": self._hits,
            "misses": self._misses,
            "hit_ratio": round(self._hits / (self._hits + self._misses), 3) if (self._hits + self._misses) > 0 else 0.0
        }


research_cache = ResearchCache()
