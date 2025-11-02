@echo off
title Gemini Personal Assistant
color 0A

cd /d "%~dp0"

echo ============================================
echo   Starting Gemini Personal Assistant...
echo ============================================
echo.

python gemini_assistant.py

if errorlevel 1 (
    echo.
    echo ============================================
    echo   Error: Failed to start assistant
    echo ============================================
    echo.
    echo Possible solutions:
    echo 1. Install Python from python.org
    echo 2. Install dependencies: pip install google-generativeai
    echo 3. Check START_HERE.txt for instructions
    echo.
    pause
)
