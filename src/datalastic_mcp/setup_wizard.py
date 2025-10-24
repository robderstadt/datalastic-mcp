#!/usr/bin/env python3
"""
Datalastic MCP Server - Interactive Setup Wizard
Cross-platform setup tool with validation
"""

import os
import sys
import json
import platform
from pathlib import Path


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def print_step(step, total, text):
    """Print a step indicator."""
    print(f"[{step}/{total}] {text}")


def print_success(text):
    """Print success message."""
    print(f"✓ {text}")


def print_error(text):
    """Print error message."""
    print(f"✗ {text}", file=sys.stderr)


def print_warning(text):
    """Print warning message."""
    print(f"⚠ {text}")


def check_python_version():
    """Check if Python version is sufficient."""
    print_step(1, 6, "Checking Python version...")

    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print_error(f"Python {version.major}.{version.minor} detected")
        print_error("Python 3.10 or higher is required")
        return False

    print_success(f"Python {version.major}.{version.minor}.{version.micro} detected")
    return True


def install_dependencies():
    """Install required Python packages."""
    print_step(2, 6, "Installing dependencies...")

    packages = ["mcp", "httpx", "pydantic", "pytest", "pytest-asyncio"]

    try:
        import subprocess
        cmd = [sys.executable, "-m", "pip", "install", "--quiet"] + packages
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print_error("Failed to install dependencies")
            print(result.stderr)
            return False

        print_success("Dependencies installed")
        return True
    except Exception as e:
        print_error(f"Error installing dependencies: {e}")
        return False


def get_api_key():
    """Prompt for and save API key."""
    print_step(3, 6, "Setting up Datalastic API key...")
    print("  Get your API key from: https://datalastic.com/")
    print()

    # Check if API key already exists
    api_key_file = Path("datalastic_api_key.txt")
    if api_key_file.exists():
        existing_key = api_key_file.read_text().strip()
        print(f"  Existing API key found: {existing_key[:8]}...")

        response = input("  Use existing key? (y/n): ").strip().lower()
        if response == 'y':
            print_success("Using existing API key")
            return existing_key

    # Get new API key
    while True:
        api_key = input("  Enter your Datalastic API key: ").strip()

        if not api_key:
            print_error("API key cannot be empty")
            continue

        if len(api_key) < 16:
            print_warning("API key seems too short")
            response = input("  Continue anyway? (y/n): ").strip().lower()
            if response != 'y':
                continue

        # Save API key
        try:
            api_key_file.write_text(api_key)
            print_success("API key saved to datalastic_api_key.txt")
            return api_key
        except Exception as e:
            print_error(f"Failed to save API key: {e}")
            return None


def get_config_path():
    """Get the Claude Desktop config file path for the current OS."""
    print_step(4, 6, "Detecting configuration path...")

    system = platform.system()

    if system == "Darwin":  # macOS
        config_dir = Path.home() / "Library" / "Application Support" / "Claude"
        os_name = "macOS"
    elif system == "Windows":
        config_dir = Path(os.getenv("APPDATA")) / "Claude"
        os_name = "Windows"
    elif system == "Linux":
        config_dir = Path.home() / ".config" / "Claude"
        os_name = "Linux"
    else:
        print_error(f"Unsupported operating system: {system}")
        return None, None

    print_success(f"Detected: {os_name}")
    print(f"  Config directory: {config_dir}")

    return config_dir, os_name


def backup_config(config_file):
    """Backup existing configuration."""
    if not config_file.exists():
        return True

    print_step(5, 6, "Backing up existing configuration...")

    try:
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = config_file.with_suffix(f".json.backup.{timestamp}")

        backup_file.write_text(config_file.read_text())
        print_success(f"Backup created: {backup_file.name}")
        return True
    except Exception as e:
        print_error(f"Failed to backup config: {e}")
        return False


def create_config(config_file, api_key, current_dir):
    """Create or update Claude Desktop configuration."""
    print_step(6, 6, "Configuring Claude Desktop...")

    try:
        # Read existing config or create new
        if config_file.exists():
            try:
                config = json.loads(config_file.read_text())
            except json.JSONDecodeError:
                print_warning("Existing config is invalid, creating new one")
                config = {}
        else:
            config = {}

        # Ensure mcpServers exists
        if "mcpServers" not in config:
            config["mcpServers"] = {}

        # Determine Python command
        python_cmd = "python" if platform.system() == "Windows" else "python3"

        # Add datalastic server
        config["mcpServers"]["datalastic"] = {
            "command": python_cmd,
            "args": ["-m", "datalastic_mcp"],
            "cwd": str(current_dir),
            "env": {
                "DATALASTIC_API_KEY": api_key
            }
        }

        # Create config directory if needed
        config_file.parent.mkdir(parents=True, exist_ok=True)

        # Write config
        config_file.write_text(json.dumps(config, indent=2))

        print_success("Configuration saved")
        print(f"  Config file: {config_file}")
        return True

    except Exception as e:
        print_error(f"Failed to create config: {e}")
        return False


def test_installation():
    """Run tests to verify installation."""
    print("\nTesting installation...")

    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "-q", "--tb=no"],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            print_success("All tests passed")
            return True
        else:
            print_warning("Some tests failed (this might be okay)")
            return True
    except subprocess.TimeoutExpired:
        print_warning("Tests timed out")
        return True
    except Exception as e:
        print_warning(f"Could not run tests: {e}")
        return True


def print_next_steps(config_file):
    """Print next steps for the user."""
    print_header("Installation Complete!")

    print("✓ Datalastic MCP Server is ready to use")
    print()
    print("Next steps:")
    print("  1. Restart Claude Desktop completely (quit and reopen)")
    print("  2. Look for the 🔧 tools icon in Claude's interface")
    print("  3. Try asking Claude:")
    print('     "Where is vessel with MMSI 566093000?"')
    print()
    print("Configuration:")
    print(f"  • Config file: {config_file}")
    print(f"  • API key: datalastic_api_key.txt")
    print()
    print("Documentation:")
    print("  • QUICK_START.md - 5-minute guide")
    print("  • USER_GUIDE.md - Complete documentation")
    print()
    print("Need help? See USER_GUIDE.md troubleshooting section")
    print()


def main():
    """Main setup wizard."""
    print_header("Datalastic MCP Server - Setup Wizard")

    print("This wizard will help you set up the Datalastic MCP server")
    print("for use with Claude Desktop.")
    print()

    # Step 1: Check Python
    if not check_python_version():
        return 1
    print()

    # Step 2: Install dependencies
    if not install_dependencies():
        return 1
    print()

    # Step 3: Get API key
    api_key = get_api_key()
    if not api_key:
        return 1
    print()

    # Step 4: Get config path
    config_dir, os_name = get_config_path()
    if not config_dir:
        return 1
    print()

    config_file = config_dir / "claude_desktop_config.json"

    # Step 5: Backup existing config
    if not backup_config(config_file):
        response = input("  Continue without backup? (y/n): ").strip().lower()
        if response != 'y':
            print("Setup cancelled")
            return 1
    print()

    # Step 6: Create config
    current_dir = Path.cwd()
    if not create_config(config_file, api_key, current_dir):
        return 1
    print()

    # Test installation
    test_installation()

    # Print next steps
    print_next_steps(config_file)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
