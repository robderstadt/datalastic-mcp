"""Caching layer for Datalastic API responses."""

import time
from typing import Any, Dict, Optional
from dataclasses import dataclass
import hashlib
import json


@dataclass
class CacheEntry:
    """Represents a cached API response."""
    data: Any
    timestamp: float
    ttl: float

    def is_expired(self) -> bool:
        """Check if the cache entry has expired."""
        return time.time() - self.timestamp > self.ttl


class APICache:
    """
    Simple in-memory cache for API responses.

    Different TTLs for different types of data:
    - Vessel positions: 30-60 seconds (frequently changing)
    - Vessel static info: 5-10 minutes (rarely changes)
    - Port info: 1 hour (almost never changes)
    """

    def __init__(self):
        self._cache: Dict[str, CacheEntry] = {}
        self._hit_count = 0
        self._miss_count = 0

    def _make_key(self, endpoint: str, params: Dict[str, Any]) -> str:
        """
        Create a cache key from endpoint and parameters.

        Args:
            endpoint: API endpoint
            params: Request parameters

        Returns:
            Cache key string
        """
        # Sort params for consistent keys
        sorted_params = json.dumps(params, sort_keys=True)
        key_string = f"{endpoint}:{sorted_params}"
        return hashlib.md5(key_string.encode()).hexdigest()

    def get(self, endpoint: str, params: Dict[str, Any]) -> Optional[Any]:
        """
        Get cached response if available and not expired.

        Args:
            endpoint: API endpoint
            params: Request parameters

        Returns:
            Cached data or None if not found/expired
        """
        key = self._make_key(endpoint, params)
        entry = self._cache.get(key)

        if entry is None:
            self._miss_count += 1
            return None

        if entry.is_expired():
            # Remove expired entry
            del self._cache[key]
            self._miss_count += 1
            return None

        self._hit_count += 1
        return entry.data

    def set(
        self,
        endpoint: str,
        params: Dict[str, Any],
        data: Any,
        ttl: float
    ) -> None:
        """
        Store response in cache.

        Args:
            endpoint: API endpoint
            params: Request parameters
            data: Response data to cache
            ttl: Time to live in seconds
        """
        key = self._make_key(endpoint, params)
        self._cache[key] = CacheEntry(
            data=data,
            timestamp=time.time(),
            ttl=ttl
        )

    def clear(self) -> None:
        """Clear all cached entries."""
        self._cache.clear()
        self._hit_count = 0
        self._miss_count = 0

    def clear_expired(self) -> int:
        """
        Remove all expired entries from cache.

        Returns:
            Number of entries removed
        """
        expired_keys = [
            key for key, entry in self._cache.items()
            if entry.is_expired()
        ]

        for key in expired_keys:
            del self._cache[key]

        return len(expired_keys)

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Dictionary with cache stats
        """
        total_requests = self._hit_count + self._miss_count
        hit_rate = (
            self._hit_count / total_requests * 100
            if total_requests > 0
            else 0
        )

        return {
            "entries": len(self._cache),
            "hits": self._hit_count,
            "misses": self._miss_count,
            "hit_rate": round(hit_rate, 2),
        }


# Default TTL values for different endpoint types (in seconds)
CACHE_TTL = {
    "vessel": 60,          # 1 minute for vessel positions
    "vessel_pro": 60,      # 1 minute for detailed vessel data
    "vessel_info": 300,    # 5 minutes for vessel specifications
    "vessel_bulk": 60,     # 1 minute for bulk vessel data
    "vessel_inradius": 45, # 45 seconds for area searches
    "port_find": 3600,     # 1 hour for port information
    "vessel_history": 600, # 10 minutes for historical data (rarely changes)
}


def get_cache_ttl(endpoint: str) -> float:
    """
    Get the appropriate cache TTL for an endpoint.

    Args:
        endpoint: API endpoint name

    Returns:
        TTL in seconds
    """
    return CACHE_TTL.get(endpoint, 60)  # Default to 60 seconds
