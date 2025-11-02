@echo off
echo ============================================
echo   Gemini Personal Assistant - Setup
echo ============================================
echo.

echo Installing required packages...
pip install google-generativeai colorama python-dotenv

echo.
echo ============================================
echo Setup complete!
echo.
echo NEXT STEPS:
echo 1. Get your API key from: https://makersuite.google.com/app/apikey
echo 2. Set environment variable: 
echo    setx GEMINI_API_KEY "your-api-key-here"
echo 3. Restart your terminal
echo 4. Run: python gemini_assistant.py
echo ============================================
pause
