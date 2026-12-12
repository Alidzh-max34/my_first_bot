@echo off
chcp 65001 > nul
cd /d "%~dp0"
title Проверка настроек Telegram-бота

if not exist ".venv\Scripts\python.exe" (
    echo Сначала запустите INSTALL_AND_RUN.bat для установки библиотек.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" check_setup.py
echo.
pause
