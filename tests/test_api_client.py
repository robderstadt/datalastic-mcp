"""Tests for the Datalastic API client."""

import pytest
import time
from unittest.mock import AsyncMock, MagicMock, patch
from src.datalastic_mcp.api_client import (
    DatalasticClient,
    IdentifierType,
    PortType,
    AuthenticationError,
    RateLimitError,
    NotFoundError,
    DatalasticAPIError,
)


@pytest.fixture
def mock_api_key():
    """Fixture providing a mock API key."""
    return "test_api_key_12345"


@pytest.fixture
def client(mock_api_key):
    """Fixture providing a DatalasticClient instance."""
    return DatalasticClient(mock_api_key, enable_cache=True)


@pytest.fixture
def client_no_cache(mock_api_key):
    """Fixture providing a DatalasticClient instance without caching."""
    return DatalasticClient(mock_api_key, enable_cache=False)


def test_client_initialization(mock_api_key):
    """Test client initialization."""
    client = DatalasticClient(mock_api_key)
    assert client.api_key == mock_api_key
    assert client.cache is not None


def test_client_initialization_no_cache(mock_api_key):
    """Test client initialization without cache."""
    client = DatalasticClient(mock_api_key, enable_cache=False)
    assert client.cache is None


def test_client_no_api_key():
    """Test that client requires API key."""
    with pytest.raises(AuthenticationError):
        DatalasticClient("")


def test_rate_limit_tracking(client):
    """Test rate limit request tracking."""
    initial_info = client.get_rate_limit_info()
    assert initial_info["requests_this_hour"] == 0

    # Simulate a request
    client._track_request()

    info = client.get_rate_limit_info()
    assert info["requests_this_hour"] == 1


def test_rate_limit_reset(client):
    """Test rate limit counter resets after hour."""
    # Make some requests
    client._track_request()
    client._track_request()

    assert client.get_rate_limit_info()["requests_this_hour"] == 2

    # Simulate time passing (move reset time to past)
    client._rate_limit_reset_time = time.time() - 1

    # Next request should reset counter
    client._track_request()

    info = client.get_rate_limit_info()
    assert info["requests_this_hour"] == 1


def test_cache_stats_enabled(client):
    """Test getting cache stats when cache is enabled."""
    stats = client.get_cache_stats()
    assert stats is not None
    assert "hits" in stats
    assert "misses" in stats


def test_cache_stats_disabled(client_no_cache):
    """Test getting cache stats when cache is disabled."""
    stats = client_no_cache.get_cache_stats()
    assert stats is None


def test_clear_cache(client):
    """Test clearing the cache."""
    # This should not raise an error
    client.clear_cache()

    stats = client.get_cache_stats()
    assert stats["entries"] == 0


@pytest.mark.asyncio
async def test_caching_works(client):
    """Test that caching reduces API calls."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {"name": "MAERSK CHENNAI"},
        "meta": {"success": True}
    }

    with patch.object(client.client, 'get', new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response

        # First call - should hit API
        result1 = await client.get_vessel_location(
            IdentifierType.MMSI,
            "566093000"
        )

        # Second call with same params - should use cache
        result2 = await client.get_vessel_location(
            IdentifierType.MMSI,
            "566093000"
        )

        # API should only be called once
        assert mock_get.call_count == 1

        # Results should be the same
        assert result1 == result2

        # Cache stats should show 1 hit
        stats = client.get_cache_stats()
        assert stats["hits"] == 1
        assert stats["misses"] == 1


@pytest.mark.asyncio
async def test_no_caching_when_disabled(client_no_cache):
    """Test that caching is bypassed when disabled."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {"name": "MAERSK CHENNAI"},
        "meta": {"success": True}
    }

    with patch.object(client_no_cache.client, 'get', new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response

        # Two calls
        await client_no_cache.get_vessel_location(
            IdentifierType.MMSI,
            "566093000"
        )
        await client_no_cache.get_vessel_location(
            IdentifierType.MMSI,
            "566093000"
        )

        # API should be called twice (no caching)
        assert mock_get.call_count == 2


@pytest.mark.asyncio
async def test_authentication_error_handling(client):
    """Test authentication error handling."""
    mock_response = MagicMock()
    mock_response.status_code = 401

    with patch.object(client.client, 'get', new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response

        with pytest.raises(AuthenticationError):
            await client.get_vessel_location(
                IdentifierType.MMSI,
                "566093000"
            )


@pytest.mark.asyncio
async def test_rate_limit_error_handling(client):
    """Test rate limit error handling."""
    mock_response = MagicMock()
    mock_response.status_code = 429

    with patch.object(client.client, 'get', new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response

        with pytest.raises(RateLimitError):
            await client.get_vessel_location(
                IdentifierType.MMSI,
                "566093000"
            )


@pytest.mark.asyncio
async def test_not_found_error_handling(client):
    """Test not found error handling."""
    mock_response = MagicMock()
    mock_response.status_code = 404

    with patch.object(client.client, 'get', new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_response

        with pytest.raises(NotFoundError):
            await client.get_vessel_location(
                IdentifierType.MMSI,
                "999999999"
            )


def test_port_type_enum():
    """Test PortType enum values."""
    assert PortType.PORT.value == "Port"
    assert PortType.ANCHORAGE.value == "Anchorage"
    assert PortType.MARINA.value == "Marina"


def test_identifier_type_enum():
    """Test IdentifierType enum values."""
    assert IdentifierType.UUID.value == "uuid"
    assert IdentifierType.MMSI.value == "mmsi"
    assert IdentifierType.IMO.value == "imo"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
