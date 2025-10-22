@echo off
title Health Platform
echo ========================================
echo    HEALTH PLATFORM
echo ========================================
echo.
echo Starting Health Platform...
echo.
echo Installing Python dependencies...
cd backend
pip install -r requirements.txt
pip install fuzzywuzzy python-levenshtein
cd ..
echo.
echo Starting backend server...
start "Health Platform Backend" cmd /k "cd backend && python app.py"
echo.
echo Opening frontend...
start "" "frontend/index.html"
echo.
echo ========================================
echo Health Platform Started!
echo ========================================
echo Backend: http://localhost:5000
echo Frontend: Check your browser
echo.
pause
