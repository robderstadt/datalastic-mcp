"""Tests for the caching layer."""

import pytest
import time
from src.datalastic_mcp.cache import APICache, get_cache_ttl, CACHE_TTL


def test_cache_basic_set_get():
    """Test basic cache set and get operations."""
    cache = APICache()

    endpoint = "vessel"
    params = {"mmsi": "566093000"}
    data = {"name": "MAERSK CHENNAI", "lat": 14.0, "lon": 60.5}

    # Set cache entry
    cache.set(endpoint, params, data, ttl=60)

    # Get cache entry
    result = cache.get(endpoint, params)
    assert result == data


def test_cache_miss():
    """Test cache miss returns None."""
    cache = APICache()

    endpoint = "vessel"
    params = {"mmsi": "566093000"}

    result = cache.get(endpoint, params)
    assert result is None


def test_cache_expiration():
    """Test that cache entries expire after TTL."""
    cache = APICache()

    endpoint = "vessel"
    params = {"mmsi": "566093000"}
    data = {"name": "MAERSK CHENNAI"}

    # Set cache entry with 1 second TTL
    cache.set(endpoint, params, data, ttl=0.5)

    # Should be available immediately
    result = cache.get(endpoint, params)
    assert result == data

    # Wait for expiration
    time.sleep(0.6)

    # Should be expired now
    result = cache.get(endpoint, params)
    assert result is None


def test_cache_different_params():
    """Test that different parameters create different cache entries."""
    cache = APICache()

    endpoint = "vessel"
    params1 = {"mmsi": "566093000"}
    params2 = {"mmsi": "123456789"}
    data1 = {"name": "MAERSK CHENNAI"}
    data2 = {"name": "OTHER VESSEL"}

    cache.set(endpoint, params1, data1, ttl=60)
    cache.set(endpoint, params2, data2, ttl=60)

    result1 = cache.get(endpoint, params1)
    result2 = cache.get(endpoint, params2)

    assert result1 == data1
    assert result2 == data2


def test_cache_clear():
    """Test cache clearing."""
    cache = APICache()

    endpoint = "vessel"
    params = {"mmsi": "566093000"}
    data = {"name": "MAERSK CHENNAI"}

    cache.set(endpoint, params, data, ttl=60)
    assert cache.get(endpoint, params) == data

    cache.clear()
    assert cache.get(endpoint, params) is None


def test_cache_stats():
    """Test cache statistics tracking."""
    cache = APICache()

    endpoint = "vessel"
    params = {"mmsi": "566093000"}
    data = {"name": "MAERSK CHENNAI"}

    # Initial stats
    stats = cache.get_stats()
    assert stats["hits"] == 0
    assert stats["misses"] == 0
    assert stats["entries"] == 0

    # Cache miss
    cache.get(endpoint, params)
    stats = cache.get_stats()
    assert stats["misses"] == 1

    # Set and hit
    cache.set(endpoint, params, data, ttl=60)
    cache.get(endpoint, params)
    stats = cache.get_stats()
    assert stats["hits"] == 1
    assert stats["entries"] == 1


def test_cache_clear_expired():
    """Test clearing expired entries."""
    cache = APICache()

    # Add entries with different TTLs
    cache.set("vessel", {"mmsi": "1"}, {"name": "V1"}, ttl=0.5)
    cache.set("vessel", {"mmsi": "2"}, {"name": "V2"}, ttl=60)

    # Wait for first to expire
    time.sleep(0.6)

    # Clear expired
    removed = cache.clear_expired()
    assert removed == 1

    # Second entry should still be there
    result = cache.get("vessel", {"mmsi": "2"})
    assert result == {"name": "V2"}


def test_get_cache_ttl():
    """Test TTL retrieval for different endpoints."""
    assert get_cache_ttl("vessel") == CACHE_TTL["vessel"]
    assert get_cache_ttl("port_find") == CACHE_TTL["port_find"]
    assert get_cache_ttl("unknown_endpoint") == 60  # Default


def test_cache_hit_rate():
    """Test hit rate calculation."""
    cache = APICache()

    endpoint = "vessel"
    params = {"mmsi": "566093000"}
    data = {"name": "MAERSK CHENNAI"}

    cache.set(endpoint, params, data, ttl=60)

    # 3 hits, 1 miss
    cache.get(endpoint, params)  # hit
    cache.get(endpoint, params)  # hit
    cache.get(endpoint, params)  # hit
    cache.get("other", {"key": "val"})  # miss

    stats = cache.get_stats()
    assert stats["hits"] == 3
    assert stats["misses"] == 1
    assert stats["hit_rate"] == 75.0  # 3/4 = 75%


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
