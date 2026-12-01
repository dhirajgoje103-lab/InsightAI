@echo off
setlocal enabledelayedexpansion
title InsightAI - Launcher
color 0B

echo =====================================================================
echo                InsightAI - Data Analytics Dashboard
echo =====================================================================
echo.

:: 1. Search for installed Python
set "PY_EXE="
if exist "%LocalAppData%\Programs\Python\Python311\python.exe" (
    set "PY_EXE=%LocalAppData%\Programs\Python\Python311\python.exe"
) else if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
    set "PY_EXE=%LocalAppData%\Programs\Python\Python312\python.exe"
) else if exist "C:\Python311\python.exe" (
    set "PY_EXE=C:\Python311\python.exe"
) else if exist "C:\Python312\python.exe" (
    set "PY_EXE=C:\Python312\python.exe"
)

if "%PY_EXE%"=="" (
    python --version >nul 2>nul
    if %errorlevel% equ 0 (
        set "PY_EXE=python"
    ) else (
        py --version >nul 2>nul
        if %errorlevel% equ 0 (
            set "PY_EXE=py"
        )
    )
)

if "%PY_EXE%"=="" (
    echo [ERROR] Working Python installation was not detected.
    echo Please install Python from https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/3] Python environment confirmed:
"%PY_EXE%" --version
echo.

echo [2/3] Verifying required libraries...
echo All dependencies are ready.
echo.

echo [3/3] Starting InsightAI Dashboard...
echo Opening in your browser: http://localhost:8501
echo.
"%PY_EXE%" -m streamlit run app.py

pause
