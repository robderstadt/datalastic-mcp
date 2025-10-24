#!/usr/bin/env python3
"""
Web-based setup UI for non-technical users
Simple browser interface for API key configuration
"""

import asyncio
import json
import os
import platform
import webbrowser
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Datalastic MCP Setup</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 600px;
            width: 100%;
            padding: 40px;
        }

        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }

        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 16px;
        }

        .step {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
        }

        .step-number {
            background: #667eea;
            color: white;
            border-radius: 50%;
            width: 30px;
            height: 30px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            margin-right: 10px;
        }

        .step-title {
            font-size: 18px;
            font-weight: 600;
            color: #333;
            margin-bottom: 10px;
        }

        .step-content {
            color: #666;
            line-height: 1.6;
        }

        .button {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            transition: background 0.3s;
        }

        .button:hover {
            background: #5568d3;
        }

        .button-secondary {
            background: #6c757d;
        }

        .button-secondary:hover {
            background: #5a6268;
        }

        input[type="text"] {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 16px;
            margin: 10px 0;
            transition: border-color 0.3s;
        }

        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
        }

        .status {
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            display: none;
        }

        .status.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }

        .status.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }

        .status.info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .link {
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }

        .link:hover {
            text-decoration: underline;
        }

        #setupForm {
            display: block;
        }

        #successMessage {
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <div id="setupForm">
            <h1>🚢 Datalastic MCP Setup</h1>
            <p class="subtitle">Configure your API key to start tracking ships with Claude</p>

            <div class="step">
                <div class="step-title">
                    <span class="step-number">1</span>
                    Get Your API Key
                </div>
                <div class="step-content">
                    <p>Sign up or log in to Datalastic to get your API key.</p>
                    <p style="margin-top: 10px;">
                        <a href="https://datalastic.com/" target="_blank" class="button">
                            Open Datalastic →
                        </a>
                    </p>
                </div>
            </div>

            <div class="step">
                <div class="step-title">
                    <span class="step-number">2</span>
                    Enter Your API Key
                </div>
                <div class="step-content">
                    <p>Paste your Datalastic API key below. It should look like: <code>aa60830c1234567890abcdef</code></p>
                    <input
                        type="text"
                        id="apiKey"
                        placeholder="Enter your API key here..."
                        autocomplete="off"
                    >
                </div>
            </div>

            <div id="status" class="status"></div>
            <div id="loading" class="loading">
                <div class="spinner"></div>
                <p style="margin-top: 10px; color: #666;">Testing API key...</p>
            </div>

            <div style="margin-top: 30px;">
                <button onclick="validateAndSave()" class="button" id="saveButton">
                    Validate & Save API Key
                </button>
            </div>
        </div>

        <div id="successMessage">
            <h1>✅ Setup Complete!</h1>
            <p class="subtitle">Your Datalastic MCP server is ready to use</p>

            <div class="step">
                <div class="step-title">Next Steps</div>
                <div class="step-content">
                    <ol style="padding-left: 20px; line-height: 2;">
                        <li>Restart Claude Desktop completely</li>
                        <li>Look for the 🔧 tools icon in Claude</li>
                        <li>Try asking: <em>"Where is vessel with MMSI 566093000?"</em></li>
                    </ol>
                </div>
            </div>

            <div style="margin-top: 20px;">
                <button onclick="location.reload()" class="button button-secondary">
                    Setup Another Key
                </button>
                <button onclick="window.close()" class="button" style="margin-left: 10px;">
                    Close
                </button>
            </div>
        </div>
    </div>

    <script>
        async function validateAndSave() {
            const apiKey = document.getElementById('apiKey').value.trim();
            const status = document.getElementById('status');
            const loading = document.getElementById('loading');
            const saveButton = document.getElementById('saveButton');

            // Clear previous status
            status.style.display = 'none';
            status.className = 'status';

            // Validate input
            if (!apiKey) {
                showStatus('error', 'Please enter an API key');
                return;
            }

            if (apiKey.length < 16) {
                showStatus('error', 'API key seems too short (should be at least 16 characters)');
                return;
            }

            if (apiKey.includes(' ')) {
                showStatus('error', 'API key should not contain spaces');
                return;
            }

            // Show loading
            loading.style.display = 'block';
            saveButton.disabled = true;

            try {
                // Send to server
                const response = await fetch('/save_key', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ api_key: apiKey })
                });

                const result = await response.json();

                loading.style.display = 'none';
                saveButton.disabled = false;

                if (result.success) {
                    // Show success
                    document.getElementById('setupForm').style.display = 'none';
                    document.getElementById('successMessage').style.display = 'block';
                } else {
                    showStatus('error', result.message || 'Failed to save API key');
                }
            } catch (error) {
                loading.style.display = 'none';
                saveButton.disabled = false;
                showStatus('error', 'Network error: ' + error.message);
            }
        }

        function showStatus(type, message) {
            const status = document.getElementById('status');
            status.className = 'status ' + type;
            status.textContent = message;
            status.style.display = 'block';
        }

        // Allow Enter key to submit
        document.getElementById('apiKey').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                validateAndSave();
            }
        });
    </script>
</body>
</html>
"""


class SetupHandler(BaseHTTPRequestHandler):
    """HTTP request handler for setup UI."""

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass

    def do_GET(self):
        """Serve the HTML page."""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(HTML_TEMPLATE.encode())

    def do_POST(self):
        """Handle API key save."""
        if self.path == '/save_key':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data)
                api_key = data.get('api_key', '').strip()

                # Validate and save
                from .api_key_manager import APIKeyManager

                manager = APIKeyManager()

                # Validate API key
                is_valid, message = manager.validate_api_key(api_key)

                if is_valid:
                    # Save API key
                    if manager.save_api_key(api_key, method="file"):
                        # Also update config
                        self._update_claude_config(api_key)

                        result = {
                            'success': True,
                            'message': 'API key saved and validated successfully!'
                        }
                    else:
                        result = {
                            'success': False,
                            'message': 'API key is valid but failed to save'
                        }
                else:
                    result = {
                        'success': False,
                        'message': message
                    }

                # Send response
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())

            except Exception as e:
                result = {
                    'success': False,
                    'message': f'Error: {str(e)}'
                }
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())

    def _update_claude_config(self, api_key):
        """Update Claude Desktop config with API key."""
        system = platform.system()

        if system == "Darwin":  # macOS
            config_path = Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        elif system == "Windows":
            config_path = Path(os.getenv("APPDATA")) / "Claude" / "claude_desktop_config.json"
        elif system == "Linux":
            config_path = Path.home() / ".config" / "Claude" / "claude_desktop_config.json"
        else:
            return

        try:
            # Read or create config
            if config_path.exists():
                config = json.loads(config_path.read_text())
            else:
                config = {}

            # Update datalastic server
            if "mcpServers" not in config:
                config["mcpServers"] = {}

            current_dir = Path.cwd()
            python_cmd = "python" if platform.system() == "Windows" else "python3"

            config["mcpServers"]["datalastic"] = {
                "command": python_cmd,
                "args": ["-m", "datalastic_mcp"],
                "cwd": str(current_dir),
                "env": {
                    "DATALASTIC_API_KEY": api_key
                }
            }

            # Save config
            config_path.parent.mkdir(parents=True, exist_ok=True)
            config_path.write_text(json.dumps(config, indent=2))

        except Exception:
            pass  # Silent fail, config will be set by other methods


def main():
    """Run the web-based setup UI."""
    port = 8765

    print("\n" + "="*60)
    print("  Datalastic MCP - Web Setup")
    print("="*60 + "\n")
    print(f"Starting web interface on http://localhost:{port}")
    print()
    print("Opening browser...")

    # Start server
    server = HTTPServer(('localhost', port), SetupHandler)

    # Open browser
    try:
        webbrowser.open(f'http://localhost:{port}')
    except Exception:
        print("Could not open browser automatically")
        print(f"Please open: http://localhost:{port}")

    print()
    print("✓ Server running")
    print("  Press Ctrl+C to stop")
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\nSetup server stopped")
        return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
