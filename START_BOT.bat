@echo off
chcp 65001 > nul
cd /d "%~dp0"
title Telegram-бот

if not exist ".venv\Scripts\python.exe" (
    echo Виртуальное окружение не найдено.
    echo Сначала запустите INSTALL_AND_RUN.bat
    pause
    exit /b 1
)

".venv\Scripts\python.exe" check_setup.py
if errorlevel 1 (
    echo.
    echo Исправьте файл .env и попробуйте снова.
    pause
    exit /b 1
)
echo.
".venv\Scripts\python.exe" bot.py
pause
