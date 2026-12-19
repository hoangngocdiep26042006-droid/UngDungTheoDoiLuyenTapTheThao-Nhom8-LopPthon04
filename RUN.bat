@echo off
setlocal
cd /d "%~dp0"
call FIND_PYTHON.bat
if not defined FITORA_PYTHON goto error
"%FITORA_PYTHON%" main.py --standalone %*
if errorlevel 1 goto error
exit /b 0
:error
echo Could not start FITORA. See README.md.
pause
exit /b 1
