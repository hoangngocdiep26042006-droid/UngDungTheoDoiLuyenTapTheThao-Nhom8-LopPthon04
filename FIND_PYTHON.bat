@echo off
if defined FITORA_PYTHON goto end
if exist "%LOCALAPPDATA%\spyder-6\envs\spyder-runtime\python.exe" (
 set "FITORA_PYTHON=%LOCALAPPDATA%\spyder-6\envs\spyder-runtime\python.exe"
 goto end
)
where python >nul 2>nul
if not errorlevel 1 (
 set "FITORA_PYTHON=python"
 goto end
)
where py >nul 2>nul
if not errorlevel 1 set "FITORA_PYTHON=py"
:end
if not defined FITORA_PYTHON echo Python not found. Install Python 3.11 or 3.12, or set FITORA_PYTHON.
