@echo off
title TravelMate - Smart Travel Planner (Node.js & Express)
cd /d "%~dp0"
echo =======================================================
echo     Starting TravelMate Web App (JavaScript / Node.js)
echo =======================================================
echo.
echo Installing dependencies (if needed)...
call npm install
echo.
echo Starting Express Server...
call npm start
pause
