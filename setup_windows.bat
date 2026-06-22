@echo off
:: ============================================================
:: setup_windows.bat — One-click setup for Web Navigator
:: Run this script once after extracting the project.
:: Double-click it OR run from Command Prompt.
:: ============================================================

echo.
echo =============================================
echo  Web Navigator — Windows Setup
echo =============================================
echo.

:: Check Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. 
    echo Please install Python 3.11 or 3.12 from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo [1/6] Python found:
python --version
echo.

:: Check UV is available; if not, install it
uv --version >nul 2>&1
if errorlevel 1 (
    echo [2/6] UV not found. Installing UV...
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    echo Please close and reopen this window, then run setup_windows.bat again.
    pause
    exit /b 0
) else (
    echo [2/6] UV found:
    uv --version
)
echo.

:: Install Python dependencies
echo [3/6] Installing Python dependencies via UV...
uv sync
if errorlevel 1 (
    echo UV sync failed. Falling back to pip...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)
echo.

:: Install PyAudio via pipwin (Windows-specific)
echo [4/6] Installing PyAudio for Windows...
pip install pipwin >nul 2>&1
pipwin install pyaudio
if errorlevel 1 (
    echo WARNING: PyAudio install failed. Voice input will be unavailable.
    echo You can still use the text input mode.
)
echo.

:: Install Playwright browsers
echo [5/6] Installing Playwright browsers (Edge + Chromium)...
uv run playwright install chromium
uv run playwright install msedge
echo.

:: Remind about .env
echo [6/6] Setup complete!
echo.
echo -----------------------------------------------
echo NEXT STEPS:
echo  1. Copy .env.example to .env
echo     copy .env.example .env
echo  2. Open .env and add your GOOGLE_API_KEY
echo  3. Train the intent model:
echo     uv run python src\nlu\train_intent.py
echo  4. Run the project:
echo     uv run python main.py
echo -----------------------------------------------
echo.
pause
