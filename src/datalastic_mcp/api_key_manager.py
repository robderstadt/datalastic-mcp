#!/usr/bin/env python3
"""
API Key Manager - Secure and user-friendly API key setup
"""

import os
import sys
import webbrowser
from pathlib import Path


class APIKeyManager:
    """Manages Datalastic API key storage and retrieval."""

    def __init__(self):
        self.api_key_file = Path("datalastic_api_key.txt")
        self.env_var_name = "DATALASTIC_API_KEY"

    def get_api_key(self) -> tuple[str | None, str]:
        """
        Get API key from any source.

        Returns:
            Tuple of (api_key, source) where source is 'env', 'file', or None
        """
        # Check environment variable
        env_key = os.getenv(self.env_var_name)
        if env_key and env_key.strip():
            return env_key.strip(), "environment"

        # Check file
        if self.api_key_file.exists():
            try:
                file_key = self.api_key_file.read_text().strip()
                if file_key:
                    return file_key, "file"
            except Exception:
                pass

        # Check keyring (if available)
        try:
            import keyring
            key = keyring.get_password("datalastic-mcp", "api_key")
            if key:
                return key, "keyring"
        except ImportError:
            pass
        except Exception:
            pass

        return None, "none"

    def save_api_key(self, api_key: str, method: str = "file") -> bool:
        """
        Save API key securely.

        Args:
            api_key: The API key to save
            method: Storage method - 'file', 'keyring', or 'env'

        Returns:
            True if successful
        """
        api_key = api_key.strip()

        if method == "file":
            try:
                self.api_key_file.write_text(api_key)
                # Set restrictive permissions on Unix
                if hasattr(os, 'chmod'):
                    self.api_key_file.chmod(0o600)
                return True
            except Exception as e:
                print(f"Error saving to file: {e}", file=sys.stderr)
                return False

        elif method == "keyring":
            try:
                import keyring
                keyring.set_password("datalastic-mcp", "api_key", api_key)
                return True
            except ImportError:
                print("Keyring not available. Install with: pip install keyring")
                return False
            except Exception as e:
                print(f"Error saving to keyring: {e}", file=sys.stderr)
                return False

        elif method == "env":
            print(f"\nTo save as environment variable, add this to your shell profile:")
            print(f"  export {self.env_var_name}=\"{api_key}\"")
            print("\nOr run this now (temporary):")
            print(f"  export {self.env_var_name}=\"{api_key}\"")
            return True

        return False

    def validate_api_key(self, api_key: str) -> tuple[bool, str]:
        """
        Validate API key format and test connection.

        Returns:
            Tuple of (is_valid, message)
        """
        api_key = api_key.strip()

        # Basic format validation
        if len(api_key) < 16:
            return False, "API key seems too short (should be at least 16 characters)"

        if ' ' in api_key:
            return False, "API key should not contain spaces"

        # Test connection
        print("  Testing API key with Datalastic...", end=" ", flush=True)

        try:
            import asyncio
            from .api_client import DatalasticClient, IdentifierType

            async def test_key():
                try:
                    client = DatalasticClient(api_key, timeout=10)
                    # Try a simple query
                    await client.get_vessel_location(
                        IdentifierType.MMSI,
                        "566093000"
                    )
                    await client.close()
                    return True, "API key is valid!"
                except Exception as e:
                    return False, f"API key test failed: {str(e)}"

            result, message = asyncio.run(test_key())
            print("✓" if result else "✗")
            return result, message

        except ImportError:
            # Can't test without dependencies
            print("⚠")
            return True, "Cannot test (dependencies not installed), assuming valid"
        except Exception as e:
            print("✗")
            return False, f"Error testing API key: {str(e)}"

    def interactive_setup(self) -> str | None:
        """
        Interactive API key setup with guidance.

        Returns:
            API key if successful, None otherwise
        """
        print("\n" + "="*60)
        print("  Datalastic API Key Setup")
        print("="*60 + "\n")

        # Check if key already exists
        existing_key, source = self.get_api_key()
        if existing_key:
            print(f"✓ API key already configured (source: {source})")
            print(f"  Key: {existing_key[:8]}...{existing_key[-4:]}")
            print()

            response = input("Use existing key? (y/n): ").strip().lower()
            if response == 'y':
                return existing_key

        # Guide user to get API key
        print("To use this MCP server, you need a Datalastic API key.")
        print()
        print("📍 Step 1: Get your API key")
        print("   Go to: https://datalastic.com/")
        print()

        # Offer to open browser
        response = input("Open Datalastic website in browser? (y/n): ").strip().lower()
        if response == 'y':
            try:
                webbrowser.open("https://datalastic.com/")
                print("✓ Opened in browser")
            except Exception:
                print("⚠ Could not open browser automatically")

        print()
        print("📋 Step 2: Sign up or log in")
        print("   - Create a free account if you don't have one")
        print("   - Plans start at €99/month (they offer free trials)")
        print()
        print("🔑 Step 3: Copy your API key")
        print("   - Find your API key in the dashboard")
        print("   - It should look like: 'aa60830c1234567890abcdef'")
        print()

        # Get API key from user
        while True:
            print("="*60)
            api_key = input("Paste your API key here: ").strip()

            if not api_key:
                print("❌ API key cannot be empty")
                retry = input("Try again? (y/n): ").strip().lower()
                if retry != 'y':
                    return None
                continue

            # Validate
            print()
            is_valid, message = self.validate_api_key(api_key)

            if is_valid:
                print(f"✓ {message}")
                break
            else:
                print(f"❌ {message}")
                print()
                retry = input("Try again? (y/n): ").strip().lower()
                if retry != 'y':
                    return None

        # Choose storage method
        print()
        print("="*60)
        print("  Choose how to store your API key:")
        print("="*60)
        print()
        print("1. File (datalastic_api_key.txt) - Simple, local")
        print("2. System Keyring - Secure, encrypted")
        print("3. Environment Variable - Manual setup")
        print()

        # Check if keyring is available
        keyring_available = False
        try:
            import keyring
            keyring_available = True
        except ImportError:
            print("⚠ Note: Option 2 requires: pip install keyring")
            print()

        choice = input("Choose (1/2/3) [default: 1]: ").strip() or "1"

        method_map = {
            "1": "file",
            "2": "keyring",
            "3": "env"
        }

        method = method_map.get(choice, "file")

        if method == "keyring" and not keyring_available:
            print("\n❌ Keyring not available. Falling back to file storage.")
            method = "file"

        # Save API key
        print()
        if self.save_api_key(api_key, method):
            if method == "file":
                print(f"✓ API key saved to: {self.api_key_file.absolute()}")
            elif method == "keyring":
                print("✓ API key saved to system keyring")
            elif method == "env":
                # Instructions already printed by save_api_key
                pass

            return api_key
        else:
            print("❌ Failed to save API key")
            return None


def main():
    """Run interactive API key setup."""
    manager = APIKeyManager()

    api_key = manager.interactive_setup()

    if api_key:
        print()
        print("="*60)
        print("  ✅ API Key Setup Complete!")
        print("="*60)
        print()
        print("Next steps:")
        print("  1. Continue with the installation")
        print("  2. Or test the API key with: datalastic-healthcheck")
        return 0
    else:
        print()
        print("❌ API key setup cancelled or failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
