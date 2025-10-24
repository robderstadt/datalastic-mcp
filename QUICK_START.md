# Quick Start Guide

**Get up and running with the Datalastic MCP server in 5 minutes**

---

## Prerequisites

- Python 3.10+
- Datalastic API key ([get one here](https://datalastic.com/))
- Claude Desktop installed

---

## Installation (3 steps)

### 1. Install Dependencies
```bash
pip install mcp httpx pydantic
```

### 2. Save Your API Key
Create a file called `datalastic_api_key.txt` in the project directory:
```
your-api-key-here
```

### 3. Configure Claude Desktop

**macOS:** Edit `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows:** Edit `%APPDATA%\Claude\claude_desktop_config.json`

Add this (replace the path with your actual path):

```json
{
  "mcpServers": {
    "datalastic": {
      "command": "python3",
      "args": ["-m", "datalastic_mcp"],
      "cwd": "/full/path/to/datalastic-mcp",
      "env": {
        "DATALASTIC_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

---

## Test It

1. **Restart Claude Desktop**
2. **Ask Claude:**
   ```
   "Where is vessel with MMSI 566093000?"
   ```
3. **You should see real ship data!** ✅

---

## What You Can Do

### Track Ships in Real-Time
> "Where is the MAERSK CHENNAI right now?"

### View Ship History
> "Show me the last 7 days of movement for vessel MMSI 566093000"

### Find Ports
> "Find all ports in Rotterdam"

### Monitor Areas
> "Show me all ships within 25 nautical miles of Singapore"

### Get Ship Details
> "What are the specifications of vessel IMO 9525338?"

### Track Multiple Vessels
> "Track vessels MMSI 566093000, 123456789, and 987654321"

### Check Server Stats
> "Show me the server stats"

---

## Need More Help?

📖 **[Read the full USER_GUIDE.md](USER_GUIDE.md)** - Comprehensive documentation with examples and troubleshooting

🔧 **For Developers:** See [CLAUDE.md](CLAUDE.md) for architecture details

---

## Troubleshooting

**Claude doesn't see the tools?**
- Restart Claude Desktop completely
- Check your config file path is correct
- Verify JSON syntax is valid

**"API key not found" error?**
- Check the API key in your config file
- Try creating `datalastic_api_key.txt` instead
- Ensure no extra spaces or quotes

**Module not found?**
- Run: `pip install mcp httpx pydantic`
- Check Python version: `python3 --version`

---

**That's it!** 🚢 You're ready to track ships worldwide with Claude!

For detailed documentation, see **[USER_GUIDE.md](USER_GUIDE.md)**
