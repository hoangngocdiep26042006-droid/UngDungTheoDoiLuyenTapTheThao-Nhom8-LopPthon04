@echo off
setlocal
cd /d "%~dp0"
if exist dist\FITORA (
 echo Move the old dist\FITORA directory to a safe location before rebuilding.
 pause
 exit /b 1
)
call FIND_PYTHON.bat
if not defined FITORA_PYTHON goto error
if not exist .build_env\Scripts\python.exe "%FITORA_PYTHON%" -m venv .build_env
if errorlevel 1 goto error
".build_env\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto error
".build_env\Scripts\python.exe" -m PyInstaller --noconfirm --windowed --onedir --name FITORA --collect-all tkcalendar --collect-all babel main.py
if errorlevel 1 goto error
xcopy "data" "dist\FITORA\data\" /E /I /Y >nul
if errorlevel 1 goto error
xcopy "sample_data" "dist\FITORA\sample_data\" /E /I /Y >nul
if errorlevel 1 goto error
echo Build complete: dist\FITORA\FITORA.exe
pause
exit /b 0
:error
echo Build failed. See README.md. Use standard Windows Python 3.11 or 3.12 if venv is unavailable.
pause
exit /b 1
