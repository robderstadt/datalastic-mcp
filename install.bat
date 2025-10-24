@echo off
REM Datalastic MCP Server - Automated Installer for Windows
setlocal enabledelayedexpansion

echo ================================================
echo   Datalastic MCP Server - Easy Installer
echo ================================================
echo.

REM Check Python
echo [1/6] Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10 or higher from python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo OK: Python %PYTHON_VERSION% detected
echo.

REM Install dependencies
echo [2/6] Installing Python dependencies...
python -m pip install --quiet mcp httpx pydantic pytest pytest-asyncio
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo OK: Dependencies installed
echo.

REM Get API key
echo [3/6] Setting up Datalastic API key...
echo You can get an API key from: https://datalastic.com/
echo.
set /p API_KEY="Enter your Datalastic API key: "

if "!API_KEY!"=="" (
    echo ERROR: API key cannot be empty
    pause
    exit /b 1
)

REM Save API key
echo !API_KEY!> datalastic_api_key.txt
echo OK: API key saved
echo.

REM Detect config path
echo [4/6] Detecting Windows configuration...
set CONFIG_DIR=%APPDATA%\Claude
echo OK: Config directory: %CONFIG_DIR%
echo.

REM Create directory
if not exist "%CONFIG_DIR%" mkdir "%CONFIG_DIR%"

set CONFIG_FILE=%CONFIG_DIR%\claude_desktop_config.json
set CURRENT_DIR=%CD%

REM Backup existing config
echo [5/6] Checking for existing configuration...
if exist "%CONFIG_FILE%" (
    echo Found existing config, creating backup...
    copy "%CONFIG_FILE%" "%CONFIG_FILE%.backup.%date:~-4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%" >nul
    echo OK: Backup created
)
echo.

REM Create config
echo [6/6] Configuring Claude Desktop...

REM Create a temporary Python script to generate JSON
echo import json > temp_config.py
echo config_file = r'%CONFIG_FILE%' >> temp_config.py
echo current_dir = r'%CURRENT_DIR%' >> temp_config.py
echo api_key = r'!API_KEY!' >> temp_config.py
echo. >> temp_config.py
echo try: >> temp_config.py
echo     with open(config_file, 'r') as f: >> temp_config.py
echo         config = json.load(f) >> temp_config.py
echo except: >> temp_config.py
echo     config = {} >> temp_config.py
echo. >> temp_config.py
echo if 'mcpServers' not in config: >> temp_config.py
echo     config['mcpServers'] = {} >> temp_config.py
echo. >> temp_config.py
echo config['mcpServers']['datalastic'] = { >> temp_config.py
echo     'command': 'python', >> temp_config.py
echo     'args': ['-m', 'datalastic_mcp'], >> temp_config.py
echo     'cwd': current_dir, >> temp_config.py
echo     'env': {'DATALASTIC_API_KEY': api_key} >> temp_config.py
echo } >> temp_config.py
echo. >> temp_config.py
echo with open(config_file, 'w') as f: >> temp_config.py
echo     json.dump(config, f, indent=2) >> temp_config.py

python temp_config.py
del temp_config.py

if errorlevel 1 (
    echo ERROR: Failed to create config
    pause
    exit /b 1
)

echo OK: Claude Desktop configured
echo.

REM Run tests
echo Testing installation...
python -m pytest tests/ -q --tb=no >nul 2>&1
if errorlevel 1 (
    echo WARNING: Some tests failed ^(this might be okay^)
) else (
    echo OK: All tests passed
)
echo.

REM Success message
echo ================================================
echo          Installation Complete!
echo ================================================
echo.
echo Next steps:
echo   1. Restart Claude Desktop completely
echo   2. Look for the tools icon in Claude
echo   3. Try asking: "Where is vessel with MMSI 566093000?"
echo.
echo Configuration:
echo   Config file: %CONFIG_FILE%
echo   API key file: %CURRENT_DIR%\datalastic_api_key.txt
echo.
echo Documentation:
echo   Quick Start: QUICK_START.md
echo   User Guide: USER_GUIDE.md
echo.
echo Need help? See USER_GUIDE.md troubleshooting section
echo.
pause
