@echo off
rem Double-click to start the tracker with z.
rem Uses the Python environment from ztracking\docs\SETUP.md: a folder called venv inside this repo or next to it.
rem Close SpinView first (only one program can use the camera). Keep this black window open while tracking:
rem it shows the tracker's messages, and closing it closes the tracker.
rem Setup check without the camera: run this file with --check from a terminal.
cd /d "%~dp0.."
set PYTHONIOENCODING=utf-8
set "PY="
if exist "venv\Scripts\python.exe" set "PY=venv\Scripts\python.exe"
if not defined PY if exist "..\venv\Scripts\python.exe" set "PY=..\venv\Scripts\python.exe"
if not defined PY (
    echo No Python environment found: expected a venv folder inside or next to %CD%
    echo See ztracking\docs\SETUP.md.
    pause
    exit /b 1
)
"%PY%" ztracking\run_tracker.py %*
if errorlevel 1 (
    echo.
    echo The tracker stopped with an error ^(see above^). Take a photo of this window.
    pause
)
