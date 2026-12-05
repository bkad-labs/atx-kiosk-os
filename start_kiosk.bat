@echo off
title ATX Local Pulse - Kiosk Launcher
cd /d "%~dp0"

echo [1/3] Starting ATX Local Pulse Flask Server...
start "Kiosk Web Server" /min py -3.12 app.py

echo [2/3] Starting Privacy-First Edge-AI People Counter...
start "Edge-AI People Counter" /min py -3.12 people_counter.py

echo [3/3] Waiting 3 seconds for services to initialize...
timeout /t 3 /nobreak >nul

echo Launching Chrome in Locked Full-Screen Kiosk Mode...
start "" chrome.exe --kiosk --noerrdialogs --disable-infobars --incognito "http://localhost:5000"