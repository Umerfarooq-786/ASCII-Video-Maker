@echo off
title ASCII Video Maker
cd /d "%~dp0"
echo ======================================
echo          ASCII VIDEO MAKER
echo ======================================
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10 or newer from https://www.python.org/downloads/
  echo During installation, enable "Add Python to PATH".
  pause
  exit /b 1
)
echo Installing required packages (first run only)...
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Package installation failed. Check your internet connection.
  pause
  exit /b 1
)
echo Starting ASCII Video Maker...
py main.py
if errorlevel 1 pause
