@echo off
title Working Group 3 — Dependency Setup
cd /d "%~dp0"
set PYTHONUTF8=1
chcp 65001 >nul 2>&1

echo ========================================================
echo   Working Group 3 — Strong-Field Ionization
echo   Dependency Checker ^& Installer
echo ========================================================
echo.

:: ──────────────────────────────────────────────────────────
::  1. Python 3
:: ──────────────────────────────────────────────────────────
echo [1/5] Checking Python 3 ...
py -3 --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  ERROR: Python 3 is not installed or not in PATH.
    echo.
    echo  Please install Python 3 from:
    echo    https://www.python.org/downloads/
    echo.
    echo  IMPORTANT: During installation, check the box that says
    echo    "Add Python to PATH"
    echo.
    echo  After installing, close this window and run this script again.
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('py -3 --version 2^>^&1') do set PY_VER=%%v
echo        Found: %PY_VER%

:: ──────────────────────────────────────────────────────────
::  2. pip
:: ──────────────────────────────────────────────────────────
echo [2/5] Checking pip ...
py -3 -m pip --version >nul 2>&1
if errorlevel 1 (
    echo        pip not found. Installing pip...
    py -3 -m ensurepip --upgrade
    if errorlevel 1 (
        echo  ERROR: Could not install pip.
        echo  Try: py -3 -m ensurepip --upgrade
        pause
        exit /b 1
    )
)
echo        OK

:: ──────────────────────────────────────────────────────────
::  3. Check each required package
:: ──────────────────────────────────────────────────────────
set MISSING=
set COUNT=0

echo [3/5] Checking required Python packages ...

:: --- numpy ---
py -3 -c "import numpy" >nul 2>&1
if errorlevel 1 (
    echo        [ ] numpy — NOT FOUND
    set MISSING=%MISSING% numpy
    set /a COUNT+=1
) else (
    for /f "tokens=*" %%v in ('py -3 -c "import numpy; print(numpy.__version__)"') do echo        [x] numpy %%v
)

:: --- matplotlib ---
py -3 -c "import matplotlib" >nul 2>&1
if errorlevel 1 (
    echo        [ ] matplotlib — NOT FOUND
    set MISSING=%MISSING% matplotlib
    set /a COUNT+=1
) else (
    for /f "tokens=*" %%v in ('py -3 -c "import matplotlib; print(matplotlib.__version__)"') do echo        [x] matplotlib %%v
)

:: --- PyQt6 ---
py -3 -c "import PyQt6" >nul 2>&1
if errorlevel 1 (
    echo        [ ] PyQt6 — NOT FOUND
    set MISSING=%MISSING% PyQt6
    set /a COUNT+=1
) else (
    for /f "tokens=*" %%v in ('py -3 -c "from PyQt6.QtCore import PYQT_VERSION_STR; print(PYQT_VERSION_STR)"') do echo        [x] PyQt6 %%v
)

:: ──────────────────────────────────────────────────────────
::  4. Install missing packages (with user consent)
:: ──────────────────────────────────────────────────────────
echo [4/5] Resolving dependencies ...

if "%MISSING%"=="" (
    echo        All packages already installed.
    goto check_compiler
)

echo.
echo  The following packages are missing:%MISSING%
echo.
set /p CONSENT="  Install them now? (y/n): "
if /i not "%CONSENT%"=="y" (
    echo.
    echo  Skipped. You can install manually with:
    echo    py -3 -m pip install%MISSING%
    echo.
    pause
    exit /b 1
)

echo.
echo  Installing%MISSING% ...
echo.
py -3 -m pip install%MISSING%
if errorlevel 1 (
    echo.
    echo  ERROR: pip install failed. Check your internet connection
    echo  or try running this script as Administrator.
    echo.
    pause
    exit /b 1
)

echo.
echo  Packages installed successfully.

:: ──────────────────────────────────────────────────────────
::  5. Fortran compiler (optional — not required to view plots)
:: ──────────────────────────────────────────────────────────
:check_compiler
echo [5/5] Checking Fortran compiler (optional) ...

if exist "C:\MinGW\bin\g77.exe" (
    echo        [x] g77.exe found at C:\MinGW\bin\g77.exe
) else (
    echo        [ ] g77.exe NOT found at C:\MinGW\bin\g77.exe
    echo.
    echo        The Fortran compiler is only needed to RUN simulations.
    echo        You can still LOAD and VIEW pre-computed output files
    echo        from the output/ folder without the compiler.
    echo.
    echo        To install: copy MinGW to C:\MinGW\
    echo        (ask your course instructor for the installer)
)

:: ──────────────────────────────────────────────────────────
::  Done
:: ──────────────────────────────────────────────────────────
echo.
echo ========================================================
echo   Setup complete!
echo ========================================================
echo.
echo   To launch the GUI, double-click:  run.bat
echo   Or run:  py -3 app/gui.py
echo.
pause
