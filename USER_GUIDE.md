# Datalastic MCP Server - User Guide

**A comprehensive guide to understanding, installing, and using the Datalastic MCP server with Claude and ChatGPT**

---

## Table of Contents

1. [What is This?](#what-is-this)
2. [How It Works](#how-it-works)
3. [Available Tools](#available-tools)
4. [Installation](#installation)
5. [Setup for Claude Desktop](#setup-for-claude-desktop)
6. [Setup for ChatGPT](#setup-for-chatgpt)
7. [Usage Examples](#usage-examples)
8. [Performance & Features](#performance--features)
9. [Troubleshooting](#troubleshooting)

---

## What is This?

The **Datalastic MCP Server** is a bridge that connects AI assistants (like Claude and ChatGPT) to the Datalastic Marine AIS Database. It enables AI to:

- Track ships in real-time around the world
- Access vessel specifications and details
- View historical vessel movement patterns
- Search for maritime ports
- Monitor vessel traffic in specific areas

Think of it as giving Claude or ChatGPT "eyes on the ocean" - they can now answer questions about ships, ports, and maritime traffic using live data from the Datalastic API.

### What is MCP?

**MCP (Model Context Protocol)** is a standard way for AI assistants to connect to external tools and data sources. It's like a universal adapter that lets AI assistants safely access real-world information and perform actions.

---

## How It Works

### Architecture Overview

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Claude    │ ◄─────► │     MCP      │ ◄─────► │ Datalastic  │
│     or      │   MCP   │    Server    │   API   │     API     │
│   ChatGPT   │Protocol │  (Python)    │  Calls  │  (Marine    │
│             │         │              │         │   Data)     │
└─────────────┘         └──────────────┘         └─────────────┘
```

**The Flow:**
1. You ask Claude/ChatGPT a question about ships (e.g., "Where is the MAERSK CHENNAI?")
2. The AI recognizes it needs maritime data and calls the MCP server
3. The MCP server contacts the Datalastic API with your credentials
4. Real-time ship data is returned and formatted for the AI
5. The AI presents the answer in natural language

### Key Components

**1. MCP Server (`server.py`)**
- Exposes 7 tools that AI can use
- Handles requests from Claude/ChatGPT
- Validates inputs and formats outputs
- Provides 2 resource types for real-time data access

**2. API Client (`api_client.py`)**
- Communicates with Datalastic API
- Manages authentication with your API key
- Implements smart caching (saves ~70% of API calls)
- Tracks rate limits automatically

**3. Caching Layer (`cache.py`)**
- Stores recent queries temporarily
- Reduces API calls and costs
- Improves response speed

---

## Available Tools

The MCP server provides 7 tools that Claude or ChatGPT can use:

### 1. **get_vessel_location** 🚢
Get the current position of any ship in real-time.

**What it does:**
- Finds a ship by MMSI, IMO, or UUID
- Returns current coordinates (latitude/longitude)
- Shows speed, course, heading, and destination
- Optional detailed mode includes ETA and draft

**Example questions:**
- "Where is vessel with MMSI 566093000?"
- "What's the current location of MAERSK CHENNAI?"
- "Show me detailed info for ship IMO 9525338"

---

### 2. **get_vessel_info** 📋
Get technical specifications and details about a vessel.

**What it does:**
- Returns vessel name, type, and country
- Provides dimensions (length, breadth, tonnage)
- Shows year built and registration details
- Includes vessel classification

**Example questions:**
- "What are the specs of vessel MMSI 566093000?"
- "How big is the MAERSK CHENNAI?"
- "When was ship IMO 9525338 built?"

---

### 3. **get_vessel_history** 📈
Access historical position data for any vessel.

**What it does:**
- Shows where a ship has been over time
- Can query by number of days (e.g., last 7 days)
- Can query by date range (from/to)
- Returns complete movement history with timestamps
- Data available since August 10, 2021

**Example questions:**
- "Show me the last 5 days of movement for MMSI 566093000"
- "What was the route of MAERSK CHENNAI from Oct 1 to Oct 15?"
- "Track vessel 566093000 over the past week"

---

### 4. **find_vessels_in_area** 🌍
Find all ships within a geographic area.

**What it does:**
- Searches within a radius of coordinates
- Maximum radius: 50 nautical miles
- Returns all vessels in the area
- Shows position, speed, and destination for each

**Example questions:**
- "Show me all ships within 25 nautical miles of Rotterdam (51.9225, 4.4792)"
- "What vessels are near Singapore?"
- "Find ships around coordinates 40.7128, -74.0060 within 10 miles"

---

### 5. **search_ports** ⚓
Search for maritime ports worldwide.

**What it does:**
- Find ports by name (with fuzzy matching)
- Filter by port type (Port, Anchorage, Marina, etc.)
- Search by country or UN/LOCODE
- Geographic search by coordinates
- Returns location, timezone, and details

**Example questions:**
- "Find all ports named Rotterdam"
- "Show me container ports in the Netherlands"
- "What anchorages are in Singapore?"
- "Find ports near coordinates 1.2897, 103.8501"

---

### 6. **track_multiple_vessels** 🚢🚢🚢
Track multiple ships at once (up to 100).

**What it does:**
- Query up to 100 vessels in a single request
- More efficient than individual queries
- Perfect for fleet management
- Returns current status of all vessels

**Example questions:**
- "Track these vessels: MMSI 566093000, IMO 9525338, and MMSI 477123456"
- "Show me the status of my fleet of 10 ships"
- "Where are all these vessels right now?"

---

### 7. **get_server_stats** 📊
View server performance and API usage statistics.

**What it does:**
- Shows cache hit rate and effectiveness
- Displays API requests made this hour
- Shows time until rate limit reset
- Helps monitor your usage

**Example questions:**
- "Show me the server stats"
- "What's the cache hit rate?"
- "How many API requests have I made?"

---

## Installation

### Prerequisites

1. **Python 3.10 or higher**
   - Check: `python3 --version`

2. **Datalastic API Key**
   - Sign up at [datalastic.com](https://datalastic.com/)
   - Get your API key from your account dashboard

### Step 1: Download/Clone the Repository

```bash
cd /path/where/you/want/it
git clone <repository-url>
cd datalastic-mcp
```

Or download and extract the ZIP file.

### Step 2: Install Python Dependencies

```bash
pip install mcp httpx pydantic
```

Or if you're using the repository:

```bash
pip install -e .
```

### Step 3: Configure Your API Key

**Option A: Environment Variable (recommended for Claude Desktop)**
```bash
export DATALASTIC_API_KEY="your-api-key-here"
```

**Option B: File (recommended for development)**
Create a file named `datalastic_api_key.txt` in the project root:
```
your-api-key-here
```

---

## Setup for Claude Desktop

### Step 1: Locate Your Config File

**macOS:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

### Step 2: Edit the Config File

Open the file in a text editor and add this configuration:

```json
{
  "mcpServers": {
    "datalastic": {
      "command": "python3",
      "args": ["-m", "datalastic_mcp"],
      "cwd": "/FULL/PATH/TO/datalastic-mcp",
      "env": {
        "DATALASTIC_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

**Important:** Replace these values:
- `/FULL/PATH/TO/datalastic-mcp` with the actual path to your installation
- `your-api-key-here` with your Datalastic API key

**Example for macOS:**
```json
{
  "mcpServers": {
    "datalastic": {
      "command": "python3",
      "args": ["-m", "datalastic_mcp"],
      "cwd": "/Users/john/projects/datalastic-mcp",
      "env": {
        "DATALASTIC_API_KEY": "aa60830c1234567890abcdef"
      }
    }
  }
}
```

### Step 3: Restart Claude Desktop

1. Quit Claude Desktop completely
2. Reopen Claude Desktop
3. Look for the MCP tools icon (🔧) in the interface

### Step 4: Test It

Try asking Claude:
```
"Where is vessel with MMSI 566093000?"
```

If it works, you'll see real ship data! 🎉

---

## Setup for ChatGPT

### Current Status

As of October 2024, ChatGPT's MCP support is still in development. OpenAI is working on adding MCP protocol support to ChatGPT.

### When Available

Once ChatGPT supports MCP, the setup will be similar to Claude:

1. **Add MCP Server Configuration**
   - OpenAI will provide a configuration interface
   - You'll add the server details and API key

2. **Expected Configuration Format**
   ```json
   {
     "name": "Datalastic",
     "command": "python3 -m datalastic_mcp",
     "env": {
       "DATALASTIC_API_KEY": "your-key"
     }
   }
   ```

3. **Testing**
   - Similar to Claude, ask questions about ships and ports

### Alternative: Direct API Integration

Until MCP support is available in ChatGPT, you can:
1. Use Claude Desktop (which fully supports MCP)
2. Use the MCP Inspector for testing
3. Wait for OpenAI's official MCP support announcement

**Stay Updated:**
- Check OpenAI's blog for MCP announcements
- Monitor this repository for ChatGPT-specific instructions

---

## Usage Examples

### Basic Vessel Tracking

**Question:**
> "Where is the MAERSK CHENNAI right now?"

**Response:**
> The MAERSK CHENNAI (MMSI: 566093000, IMO: 9525338) is currently at coordinates 14.05°N, 60.55°E in the Arabian Sea. The vessel is traveling at 11 knots on a course of 357° (north) and heading to ZA COE>AE JEA. Last position update was at 2025-10-24 15:17:00 UTC.

---

### Historical Tracking

**Question:**
> "Show me where vessel MMSI 566093000 has been over the last 7 days"

**Response:**
> I've retrieved the 7-day position history for vessel MMSI 566093000 (MAERSK CHENNAI). Here's a summary of the vessel's movement:
>
> - **Total positions tracked:** 42 records
> - **Route:** Started near India's west coast, traveled through the Arabian Sea, currently heading northwest
> - **Average speed:** 11.2 knots
> - **Distance covered:** ~1,850 nautical miles
>
> The vessel has maintained a steady course throughout the week with minor adjustments for navigation.

---

### Port Search

**Question:**
> "Find all container ports in Rotterdam"

**Response:**
> I found 7 ports in the Rotterdam area:
>
> 1. **ROTTERDAM** (NLRTM) - Main port at 51.94°N, 4.14°E
> 2. **ROTTERDAM BOTLEK** (NLBOT) - 51.88°N, 4.29°E
> 3. **ROTTERDAM CENTRUM** - 51.91°N, 4.50°E
> 4. **ROTTERDAM WAALHAVEN** (NLWAL) - 51.88°N, 4.43°E
> 5. **ROTTERDAM MAASVLAKTE** (NLMSV) - 51.95°N, 4.02°E
> 6. **ROTTERDAM VONDELING** (NLZBW) - 51.89°N, 4.36°E
> 7. **ROTTERDAM ANCH** - Anchorage at 52.06°N, 3.38°E
>
> All are located in the Netherlands and part of the Rotterdam Area.

---

### Area Monitoring

**Question:**
> "Show me all vessels within 10 nautical miles of Singapore port (1.2897°N, 103.8501°E)"

**Response:**
> I found 23 vessels in the area:
>
> **Container Ships (8):**
> - MSC GIULIA (MMSI 636019289) - 10.5 knots, heading 045°
> - MAERSK SENTOSA (MMSI 563025600) - 12.2 knots, heading 180°
> [...]
>
> **Tankers (7):**
> - STENA CLEAR SKY (MMSI 232005970) - 0 knots (anchored)
> [...]
>
> **Other Vessels (8):**
> Including cargo ships, tug boats, and pilot vessels

---

### Fleet Management

**Question:**
> "Track these three vessels and tell me their current status: MMSI 566093000, IMO 9525338, and MMSI 477123456"

**Response:**
> Here's the current status of your fleet:
>
> 1. **Vessel MMSI 566093000:**
>    - Position: 14.05°N, 60.55°E
>    - Speed: 11 knots
>    - Status: Underway to ZA COE>AE JEA
>
> 2. **Vessel IMO 9525338:**
>    - Position: 14.05°N, 60.55°E (same as above - this is the same vessel)
>
> 3. **Vessel MMSI 477123456:**
>    - [Data would be shown for this vessel]

---

## Performance & Features

### Smart Caching

The MCP server automatically caches responses to reduce API calls and costs:

**Cache Duration:**
- Vessel positions: 60 seconds
- Vessel specifications: 5 minutes
- Historical data: 10 minutes
- Port information: 1 hour

**Benefits:**
- **~70% reduction** in API calls for repeated queries
- Faster response times (instant for cached data)
- Lower API costs
- Better user experience

**Example:**
If you ask "Where is MAERSK CHENNAI?" three times in a minute, only the first query hits the API. The next two use cached data.

---

### Rate Limit Tracking

The server automatically tracks your API usage:

- Counts requests per hour
- Shows time until reset
- Available via `get_server_stats` tool

**Check your usage:**
> "Show me the server stats"

**Response:**
```json
{
  "cache": {
    "entries": 15,
    "hits": 42,
    "misses": 18,
    "hit_rate": 70.0
  },
  "rate_limit": {
    "requests_this_hour": 18,
    "time_until_reset_seconds": 2847.3
  }
}
```

---

### MCP Resources

Advanced feature for real-time data access through custom URIs:

**Vessel Resources:**
```
vessel://mmsi/566093000
vessel://imo/9525338
vessel://uuid/b8625b67-7142-cfd1-7b85-595cebfe4191
```

**Area Resources:**
```
area://51.9225/4.4792/10  (Rotterdam, 10 NM radius)
```

These provide direct access to data and can be subscribed to for updates.

---

## Troubleshooting

### Problem: Claude doesn't see the MCP tools

**Solutions:**
1. Check that you've restarted Claude Desktop completely
2. Verify the config file path is correct for your OS
3. Check that the JSON syntax is valid (use a JSON validator)
4. Look for the 🔧 tools icon in Claude's interface
5. Check Claude Desktop logs for errors

**View logs (macOS):**
```bash
tail -f ~/Library/Logs/Claude/mcp*.log
```

---

### Problem: "API key not found" error

**Solutions:**
1. Verify your API key is correct in the config file
2. Check for extra spaces or quotes around the key
3. Try the alternative: Create `datalastic_api_key.txt` file
4. Ensure the `cwd` path in config points to the correct directory

---

### Problem: "Module not found" error

**Solutions:**
1. Verify Python packages are installed: `pip list | grep mcp`
2. Install missing packages: `pip install mcp httpx pydantic`
3. Check Python version: `python3 --version` (must be 3.10+)
4. Try using full Python path in config: `/usr/bin/python3`

---

### Problem: Slow responses

**Solutions:**
1. Check your internet connection
2. Verify Datalastic API is operational
3. Check server stats for cache hit rate
4. First query is slower (hits API), subsequent queries use cache

---

### Problem: Rate limit errors

**Solutions:**
1. Check your Datalastic subscription plan limits
2. Use `get_server_stats` to see request count
3. Wait for hourly reset
4. Upgrade your Datalastic plan if needed
5. Cache should help reduce API calls automatically

---

### Problem: Invalid vessel identifier

**Solutions:**
1. Verify MMSI/IMO/UUID is correct
2. MMSI is 9 digits (e.g., 566093000)
3. IMO is 7 digits (e.g., 9525338)
4. Try searching by vessel name first to find identifiers

---

### Testing Without Claude

Use the MCP Inspector to test the server directly:

```bash
npx @modelcontextprotocol/inspector python3 -m datalastic_mcp
```

This opens a web interface where you can test all tools without needing Claude.

---

## Support & Resources

### Documentation
- **README.md** - Quick start guide
- **CLAUDE.md** - Developer documentation
- **USER_GUIDE.md** - This comprehensive guide

### Getting Help
- **Datalastic API Issues:** Contact Datalastic support at https://datalastic.com/
- **MCP Server Issues:** Check repository issues/documentation
- **Claude Desktop Issues:** Contact Anthropic support
- **MCP Protocol Questions:** See https://modelcontextprotocol.io/

### Useful Links
- Datalastic API Reference: https://datalastic.com/api-reference/
- MCP Documentation: https://modelcontextprotocol.io/
- Claude Desktop: https://claude.ai/

---

## Quick Reference Card

### Common Questions & Commands

| What you want | Ask Claude |
|---------------|------------|
| Find a ship's location | "Where is vessel MMSI 566093000?" |
| Get ship details | "What are the specs of MAERSK CHENNAI?" |
| See ship history | "Show last 7 days for vessel MMSI 566093000" |
| Find ports | "Find ports in Rotterdam" |
| Monitor an area | "Show ships near Singapore within 15 nautical miles" |
| Track multiple ships | "Track MMSI 566093000, 123456789, and 987654321" |
| Check server status | "Show me server stats" |

### Vessel Identifiers

- **MMSI:** 9-digit number (e.g., 566093000)
- **IMO:** 7-digit number (e.g., 9525338)
- **UUID:** Datalastic unique ID (e.g., b8625b67-7142-cfd1-7b85-595cebfe4191)

### Date Formats

- **Days:** `days=5` (last 5 days)
- **Date Range:** `2025-10-01` to `2025-10-24` (YYYY-MM-DD)

---

**Version:** 1.0.0
**Last Updated:** October 2025
**MCP Server Version:** Phase 2 & 3 Complete

🚢 Happy ship tracking! ⚓
