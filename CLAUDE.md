# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based MCP (Model Context Protocol) server for the **Datalastic Marine AIS Data API**. It enables AI assistants like Claude to access real-time vessel tracking, port information, and maritime data.

## Project Structure

```
src/datalastic_mcp/
├── __init__.py      # Package initialization
├── __main__.py      # Entry point for python -m datalastic_mcp
├── server.py        # MCP server with 6 tools + 2 resource types
├── api_client.py    # Datalastic API wrapper with caching & rate limiting
└── cache.py         # Intelligent caching layer with TTL management

tests/
├── test_cache.py        # Cache functionality tests (9 tests)
└── test_api_client.py   # API client tests (15 tests)
```

## Development Commands

### Running the Server

```bash
# Run the MCP server
python -m datalastic_mcp

# Test with MCP Inspector (recommended for development)
npx @modelcontextprotocol/inspector python -m datalastic_mcp
```

### API Key Configuration

The server requires a Datalastic API key, which can be provided in two ways:
1. Environment variable: `export DATALASTIC_API_KEY="your-key"`
2. File: Create `datalastic_api_key.txt` in project root with the API key

**IMPORTANT**: Never commit the API key file (it's in .gitignore).

### Installing Dependencies

```bash
pip install mcp httpx pydantic

# Or install in development mode
pip install -e .
```

## Architecture

### API Client (`api_client.py`)

The `DatalasticClient` class handles all communication with the Datalastic API:

- **Authentication**: Automatically adds API key to all requests
- **Error Handling**: Raises specific exceptions for auth errors, rate limits, not found, etc.
- **Caching**: Integrated caching layer reduces API calls by ~70%
- **Rate Limiting**: Automatic request tracking and hourly usage monitoring
- **Endpoints**: Methods for vessel tracking, vessel info, area search, port search, bulk tracking

Key methods:
- `get_vessel_location()` - Real-time vessel position and status
- `get_vessel_info()` - Vessel specifications and details
- `get_vessel_history()` - Historical position data (days or date range)
- `find_vessels_in_area()` - Geographic search for vessels (max 50 NM radius)
- `search_ports()` - Port search by name, type, location, country
- `track_multiple_vessels()` - Bulk vessel tracking (up to 100)
- `get_cache_stats()` - Cache performance metrics (hits, misses, hit rate)
- `get_rate_limit_info()` - API usage statistics (requests/hour, time until reset)
- `clear_cache()` - Manually clear all cached data

### Cache Layer (`cache.py`)

The `APICache` class provides intelligent caching:

- **TTL Management**: Different cache durations for different data types
  - Vessel positions: 60s (frequently changing)
  - Vessel specs: 5 minutes (rarely changes)
  - Port info: 1 hour (almost never changes)
- **Statistics**: Track hits, misses, and hit rate
- **Automatic Expiration**: Old entries are automatically removed
- **Key Generation**: Consistent cache keys based on endpoint + parameters

### MCP Server (`server.py`)

Implements the MCP protocol with 7 tools and 2 resource types:

**Tools:**
1. `get_vessel_location` - Track individual vessels (current position)
2. `get_vessel_info` - Get vessel specifications
3. `get_vessel_history` - Historical position data (since Aug 2021)
4. `find_vessels_in_area` - Area-based vessel search
5. `search_ports` - Port search with multiple filters
6. `track_multiple_vessels` - Fleet tracking (up to 100 vessels)
7. `get_server_stats` - Cache & rate limit statistics

**Resources:**
1. `vessel://<type>/<value>` - Real-time vessel data via URI
2. `area://<lat>/<lon>/<radius>` - Geographic area monitoring via URI

Each tool has:
- Pydantic model for input validation
- JSON schema for MCP tool definition
- Comprehensive error handling with user-friendly messages
- Automatic caching for improved performance

## Datalastic API Details

**Base URL**: `https://api.datalastic.com/api/v0`

### Vessel Identifiers
- **UUID**: Datalastic's unique vessel ID
- **MMSI**: Maritime Mobile Service Identity (9-digit number)
- **IMO**: International Maritime Organization number

### Key Endpoints
- `/vessel` - Basic vessel tracking
- `/vessel_pro` - Enhanced tracking (ETA, ATD, draft)
- `/vessel_info` - Vessel specifications
- `/vessel_history` - Historical position data (since Aug 10, 2021)
- `/vessel_bulk` - Multiple vessel tracking
- `/vessel_inradius` - Area search (lat/lon/radius)
- `/port_find` - Port search with fuzzy matching support

### Rate Limiting
The API has rate limits based on subscription tier. The client handles 429 responses with clear error messages.

## Error Handling

The implementation uses custom exceptions:
- `AuthenticationError` - Invalid/missing API key
- `RateLimitError` - Rate limit exceeded
- `NotFoundError` - Vessel/port not found
- `DatalasticAPIError` - General API errors

All tool handlers catch these exceptions and return user-friendly error messages.

## Testing

### Running the Test Suite

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
python3 -m pytest tests/ -v

# Run specific test file
python3 -m pytest tests/test_cache.py -v

# Run with coverage
python3 -m pytest tests/ --cov=src/datalastic_mcp
```

**Test Coverage:**
- 24 tests total (100% passing)
- Cache functionality: 9 tests
- API client: 15 tests (including mocking, caching, rate limiting)

### Manual Testing with MCP Inspector

1. Use MCP Inspector: `npx @modelcontextprotocol/inspector python3 -m datalastic_mcp`
2. Try example queries:
   - "Get location of vessel with MMSI 566093000"
   - "Show me the last 5 days of history for vessel MMSI 566093000"
   - "Find ports named Rotterdam"
   - "Show vessels near coordinates 51.9225, 4.4792 within 25 nautical miles"
   - "Show me server stats" (cache & rate limit info)

### Performance Monitoring

Use the `get_server_stats` tool to monitor:
- Cache hit rate (target: >70%)
- API requests per hour
- Cache entries count

Example:
```
Query: "Show me the server stats"

Response:
{
  "cache": {
    "entries": 15,
    "hits": 42,
    "misses": 18,
    "hit_rate": 70.0
  },
  "rate_limit": {
    "requests_this_hour": 18,
    "time_until_reset_seconds": 2847.3,
    "last_request_time": 1729786320.5
  }
}
```

## Configuration for Claude Desktop

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "datalastic": {
      "command": "python",
      "args": ["-m", "datalastic_mcp"],
      "cwd": "/Users/rob/projects/Datalastic/MCP",
      "env": {
        "DATALASTIC_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

## Common Development Tasks

### Adding a New Tool
1. Create Pydantic input model in `server.py`
2. Add tool definition in `list_tools()` handler
3. Add tool handler in `call_tool()` function
4. Update README.md with tool documentation

### Adding a New API Endpoint
1. Add method to `DatalasticClient` class in `api_client.py`
2. Include error handling and parameter validation
3. Create corresponding MCP tool in `server.py`

### Debugging
- Check API key is correctly loaded: `get_api_key()` function in `server.py`
- Use MCP Inspector to see raw request/response data
- Check API documentation: https://datalastic.com/api-reference/
