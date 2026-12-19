@echo off
setlocal
cd /d "%~dp0"
call FIND_PYTHON.bat
if not defined FITORA_PYTHON goto error
"%FITORA_PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 goto error
echo Installation complete.
pause
exit /b 0
:error
echo Installation failed. See README.md.
pause
exit /b 1
