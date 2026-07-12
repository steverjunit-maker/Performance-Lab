@echo off
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel% neq 0 (
  echo Python was not found. Please install Python 3.11+ and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
echo Starting Performance Lab Beta 3.5.2...
start "" http://localhost:8765
python server.py
pause
