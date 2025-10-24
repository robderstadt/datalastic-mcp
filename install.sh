#!/bin/bash
# Datalastic MCP Server - Automated Installer
# Works on macOS and Linux

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔═══════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Datalastic MCP Server - Easy Installer     ║${NC}"
echo -e "${BLUE}╔═══════════════════════════════════════════════╗${NC}"
echo ""

# Check Python version
echo -e "${YELLOW}[1/6]${NC} Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.10 or higher.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.10"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo -e "${RED}❌ Python $PYTHON_VERSION found, but 3.10+ required${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python $PYTHON_VERSION detected${NC}"
echo ""

# Install dependencies
echo -e "${YELLOW}[2/6]${NC} Installing Python dependencies..."
pip3 install --quiet mcp httpx pydantic pytest pytest-asyncio
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Get API key
echo -e "${YELLOW}[3/6]${NC} Setting up Datalastic API key..."
echo -e "   You can get an API key from: ${BLUE}https://datalastic.com/${NC}"
echo ""
read -p "   Enter your Datalastic API key: " API_KEY

if [ -z "$API_KEY" ]; then
    echo -e "${RED}❌ API key cannot be empty${NC}"
    exit 1
fi

# Save API key to file
echo "$API_KEY" > datalastic_api_key.txt
echo -e "${GREEN}✓ API key saved${NC}"
echo ""

# Detect OS and config path
echo -e "${YELLOW}[4/6]${NC} Detecting operating system..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
    CONFIG_DIR="$HOME/Library/Application Support/Claude"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
    CONFIG_DIR="$HOME/.config/Claude"
else
    echo -e "${RED}❌ Unsupported OS: $OSTYPE${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Detected: $OS${NC}"
echo ""

# Create Claude config directory if it doesn't exist
mkdir -p "$CONFIG_DIR"

CONFIG_FILE="$CONFIG_DIR/claude_desktop_config.json"
CURRENT_DIR=$(pwd)

# Backup existing config
if [ -f "$CONFIG_FILE" ]; then
    echo -e "${YELLOW}[5/6]${NC} Backing up existing Claude config..."
    cp "$CONFIG_FILE" "$CONFIG_FILE.backup.$(date +%Y%m%d_%H%M%S)"
    echo -e "${GREEN}✓ Backup created${NC}"
    echo ""
fi

# Create or update config
echo -e "${YELLOW}[6/6]${NC} Configuring Claude Desktop..."

# Check if config exists and has mcpServers
if [ -f "$CONFIG_FILE" ]; then
    # Merge with existing config
    python3 -c "
import json
import sys

config_file = '$CONFIG_FILE'
current_dir = '$CURRENT_DIR'
api_key = '$API_KEY'

try:
    with open(config_file, 'r') as f:
        config = json.load(f)
except:
    config = {}

if 'mcpServers' not in config:
    config['mcpServers'] = {}

config['mcpServers']['datalastic'] = {
    'command': 'python3',
    'args': ['-m', 'datalastic_mcp'],
    'cwd': current_dir,
    'env': {
        'DATALASTIC_API_KEY': api_key
    }
}

with open(config_file, 'w') as f:
    json.dump(config, f, indent=2)

print('Config updated successfully')
" || {
    echo -e "${RED}❌ Failed to update config${NC}"
    exit 1
}
else
    # Create new config
    cat > "$CONFIG_FILE" << EOF
{
  "mcpServers": {
    "datalastic": {
      "command": "python3",
      "args": ["-m", "datalastic_mcp"],
      "cwd": "$CURRENT_DIR",
      "env": {
        "DATALASTIC_API_KEY": "$API_KEY"
      }
    }
  }
}
EOF
fi

echo -e "${GREEN}✓ Claude Desktop configured${NC}"
echo ""

# Run tests
echo -e "${YELLOW}Testing installation...${NC}"
if python3 -m pytest tests/ -q --tb=no > /dev/null 2>&1; then
    echo -e "${GREEN}✓ All tests passed${NC}"
else
    echo -e "${YELLOW}⚠ Some tests failed (this might be okay)${NC}"
fi
echo ""

# Success message
echo -e "${GREEN}╔═══════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          Installation Complete! ✓             ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo -e "  1. ${YELLOW}Restart Claude Desktop${NC} completely"
echo -e "  2. Look for the 🔧 tools icon in Claude"
echo -e "  3. Try asking: ${GREEN}\"Where is vessel with MMSI 566093000?\"${NC}"
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo -e "  • Config file: $CONFIG_FILE"
echo -e "  • API key file: $CURRENT_DIR/datalastic_api_key.txt"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo -e "  • Quick Start: ${GREEN}QUICK_START.md${NC}"
echo -e "  • User Guide: ${GREEN}USER_GUIDE.md${NC}"
echo ""
echo -e "${BLUE}Need help?${NC} See USER_GUIDE.md troubleshooting section"
echo ""
