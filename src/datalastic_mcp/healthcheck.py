#!/usr/bin/env python3
"""
Datalastic MCP Server - Health Check
Validates installation and configuration
"""

import asyncio
import json
import os
import platform
import sys
from pathlib import Path


def print_section(title):
    """Print a section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def check_mark(success):
    """Return a check mark or X."""
    return "✓" if success else "✗"


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    required = (3, 10)
    success = version >= required

    status = check_mark(success)
    print(f"{status} Python Version: {version.major}.{version.minor}.{version.micro}")

    if not success:
        print(f"  ERROR: Python 3.10+ required")

    return success


def check_dependencies():
    """Check if required packages are installed."""
    print("\n" + check_mark(True) + " Checking Dependencies:")

    packages = ["mcp", "httpx", "pydantic"]
    all_installed = True

    for package in packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - NOT INSTALLED")
            all_installed = False

    return all_installed


def check_api_key():
    """Check if API key is configured."""
    # Check environment variable
    env_key = os.getenv("DATALASTIC_API_KEY")

    # Check file
    api_key_file = Path("datalastic_api_key.txt")
    file_key = None
    if api_key_file.exists():
        file_key = api_key_file.read_text().strip()

    if env_key:
        print(f"{check_mark(True)} API Key (environment): {env_key[:8]}...")
        return True, env_key
    elif file_key:
        print(f"{check_mark(True)} API Key (file): {file_key[:8]}...")
        return True, file_key
    else:
        print(f"{check_mark(False)} API Key: NOT FOUND")
        print("  Set DATALASTIC_API_KEY env var or create datalastic_api_key.txt")
        return False, None


def check_config_file():
    """Check Claude Desktop configuration."""
    system = platform.system()

    if system == "Darwin":  # macOS
        config_path = Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    elif system == "Windows":
        config_path = Path(os.getenv("APPDATA")) / "Claude" / "claude_desktop_config.json"
    elif system == "Linux":
        config_path = Path.home() / ".config" / "Claude" / "claude_desktop_config.json"
    else:
        print(f"{check_mark(False)} Config File: Unsupported OS")
        return False

    if not config_path.exists():
        print(f"{check_mark(False)} Config File: NOT FOUND")
        print(f"  Expected at: {config_path}")
        return False

    try:
        config = json.loads(config_path.read_text())

        if "mcpServers" not in config:
            print(f"{check_mark(False)} Config File: Missing 'mcpServers'")
            return False

        if "datalastic" not in config["mcpServers"]:
            print(f"{check_mark(False)} Config File: 'datalastic' server not configured")
            return False

        print(f"{check_mark(True)} Config File: Found and valid")
        print(f"  Path: {config_path}")

        datalastic_config = config["mcpServers"]["datalastic"]
        print(f"  Command: {datalastic_config.get('command')}")
        print(f"  CWD: {datalastic_config.get('cwd')}")

        return True

    except json.JSONDecodeError:
        print(f"{check_mark(False)} Config File: INVALID JSON")
        return False
    except Exception as e:
        print(f"{check_mark(False)} Config File: Error reading - {e}")
        return False


async def test_api_connection(api_key):
    """Test connection to Datalastic API."""
    if not api_key:
        print(f"{check_mark(False)} API Connection: No API key to test")
        return False

    try:
        from src.datalastic_mcp.api_client import DatalasticClient, IdentifierType

        print(f"{check_mark(True)} API Connection: Testing...")

        client = DatalasticClient(api_key, timeout=10)

        # Try a simple query
        result = await client.get_vessel_location(
            IdentifierType.MMSI,
            "566093000"
        )

        if "data" in result:
            print(f"{check_mark(True)} API Connection: SUCCESS")
            print(f"  Test vessel: {result['data'].get('name', 'Unknown')}")
            await client.close()
            return True
        else:
            print(f"{check_mark(False)} API Connection: Unexpected response")
            await client.close()
            return False

    except Exception as e:
        print(f"{check_mark(False)} API Connection: FAILED")
        print(f"  Error: {str(e)}")
        return False


def check_mcp_server():
    """Check if MCP server can be imported."""
    try:
        from src.datalastic_mcp import server
        print(f"{check_mark(True)} MCP Server: Importable")
        return True
    except ImportError as e:
        print(f"{check_mark(False)} MCP Server: Import failed")
        print(f"  Error: {e}")
        return False


def test_cache():
    """Test cache functionality."""
    try:
        from src.datalastic_mcp.cache import APICache

        cache = APICache()
        cache.set("test", {"key": "value"}, {"result": "data"}, 60)
        result = cache.get("test", {"key": "value"})

        if result == {"result": "data"}:
            print(f"{check_mark(True)} Cache System: Working")
            return True
        else:
            print(f"{check_mark(False)} Cache System: Failed")
            return False

    except Exception as e:
        print(f"{check_mark(False)} Cache System: Error - {e}")
        return False


async def run_health_check():
    """Run all health checks."""
    print_section("Datalastic MCP Server - Health Check")

    results = {}

    # System checks
    print("\n📋 System Requirements")
    results['python'] = check_python_version()
    results['dependencies'] = check_dependencies()

    # Configuration checks
    print("\n⚙️  Configuration")
    results['api_key'], api_key = check_api_key()
    results['config'] = check_config_file()

    # Module checks
    print("\n🔧 MCP Server")
    results['mcp_server'] = check_mcp_server()
    results['cache'] = test_cache()

    # API connection test
    if results['api_key'] and api_key:
        print("\n🌐 API Connection")
        results['api_connection'] = await test_api_connection(api_key)
    else:
        results['api_connection'] = False

    # Summary
    print_section("Summary")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"\nTests Passed: {passed}/{total}")
    print()

    if all(results.values()):
        print("✅ All checks passed! Your installation is ready to use.")
        print()
        print("Next steps:")
        print("  1. Restart Claude Desktop")
        print("  2. Ask Claude: 'Where is vessel with MMSI 566093000?'")
        return 0
    else:
        print("❌ Some checks failed. Please review the errors above.")
        print()
        print("Common solutions:")

        if not results['dependencies']:
            print("  • Install dependencies: pip install mcp httpx pydantic")

        if not results['api_key']:
            print("  • Set API key: Create datalastic_api_key.txt with your key")

        if not results['config']:
            print("  • Run setup: python3 setup_wizard.py")

        if not results.get('api_connection', True):
            print("  • Check API key validity at https://datalastic.com/")

        print()
        print("See USER_GUIDE.md for detailed troubleshooting")
        return 1


def main():
    """Main entry point."""
    try:
        return asyncio.run(run_health_check())
    except KeyboardInterrupt:
        print("\n\nHealth check cancelled")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
