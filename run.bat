@echo off
title CyberLab - Bug Hunting Platform
color 0A

echo ========================================================
echo CYBERLAB: BUG HUNTING ^& VULNERABILITY ANALYSIS PLATFORM
echo ========================================================
echo.
echo Installing requirements...
pip install -r requirements.txt >nul 2>&1

echo Starting Backend Server...
cd backend
start cmd /k "python app.py"

echo.
echo Opening Dashboard...
timeout /t 3 >nul
start http://localhost:5000/

echo.
echo CyberLab is running!
echo Keep the backend terminal open.
echo To exit, close both terminal windows.
pause
