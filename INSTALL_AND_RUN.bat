@echo off
chcp 65001 > nul
cd /d "%~dp0"
title Установка и запуск Telegram-бота

echo =============================================
echo   УСТАНОВКА TELEGRAM-БОТА
echo =============================================
echo.

set "PYTHON_CMD="

python --version >nul 2>nul
if not errorlevel 1 set "PYTHON_CMD=python"

if not defined PYTHON_CMD (
    py --version >nul 2>nul
    if not errorlevel 1 set "PYTHON_CMD=py"
)

if not defined PYTHON_CMD (
    echo ОШИБКА: Python не найден.
    echo Установите Python и включите пункт Add Python to PATH.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Создаю виртуальное окружение...
    %PYTHON_CMD% -m venv .venv
    if errorlevel 1 goto :error
) else (
    echo [1/3] Виртуальное окружение уже существует.
)

echo [2/3] Устанавливаю необходимые библиотеки...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo [3/3] Проверяю файл .env...
".venv\Scripts\python.exe" check_setup.py
if errorlevel 1 goto :error

echo.
echo Запускаю бота...
echo Для остановки нажмите Ctrl+C.
".venv\Scripts\python.exe" bot.py
pause
exit /b 0

:error
echo.
echo Установка или запуск завершились с ошибкой.
pause
exit /b 1
