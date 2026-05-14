@echo off
title Dispersion Compensation — CPA Laser GUI
cd /d "%~dp0"
set PYTHONUTF8=1
chcp 65001 >nul 2>&1

echo ============================================
echo  Working Group 2 — CPA Laser Simulator
echo ============================================
echo.

:: ── Check Python ──────────────────────────────────────────
py -3 --version >nul 2>&1
if errorlevel 1 (
    echo  ERROR: Python 3 not found.
    echo  Install Python from https://python.org
    echo  Make sure to check "Add Python to PATH" during install.
    echo.
    echo  After installing, run requirements.bat first,
    echo  then try run.bat again.
    pause
    exit /b 1
)

:: ── Check required packages ───────────────────────────────
set NEED_INSTALL=0
py -3 -c "import PyQt6" >nul 2>&1
if errorlevel 1 set NEED_INSTALL=1
py -3 -c "import matplotlib" >nul 2>&1
if errorlevel 1 set NEED_INSTALL=1
py -3 -c "import numpy" >nul 2>&1
if errorlevel 1 set NEED_INSTALL=1

if %NEED_INSTALL%==1 (
    echo  Some required packages are missing.
    echo  Running requirements.bat to install them...
    echo.
    call "%~dp0requirements.bat"
    if errorlevel 1 (
        echo  Setup failed. Please fix the errors above and try again.
        pause
        exit /b 1
    )
    echo.
)

:: ── Launch GUI ────────────────────────────────────────────
echo Starting GUI...
py -3 app/gui.py

if errorlevel 1 (
    echo.
    echo The GUI exited with an error. See above for details.
    pause
)
