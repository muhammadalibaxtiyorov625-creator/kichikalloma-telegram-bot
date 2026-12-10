@echo off
title Kichik Alloma AI + AI Antigravity Launcher
echo ============================================================
echo   KICHIK ALLOMA MINI APP + TELEGRAM BOT + AI ANTIGRAVITY
echo ============================================================

echo [1/2] AI Antigravity serveri ishga tushmoqda (Port 2001)...
start "AI Antigravity (Port 2001)" cmd /k "cd /d ""c:\Users\user\Desktop\ai antigravity"" && python app.py"
timeout /t 2 /nobreak >nul

echo [2/2] Kichik Alloma Telegram Bot va Mini App serveri ishga tushmoqda (Port 8080)...
start "Kichik Alloma Bot & Mini App (Port 8080)" cmd /k "cd /d ""c:\Users\user\Desktop\tekegram"" && python main.py"

echo.
echo ============================================================
echo [OK] Barcha xizmatlar ishga tushirildi!
echo - AI Antigravity: http://localhost:2001
echo - Mini App:       http://localhost:8080
echo ============================================================
pause
