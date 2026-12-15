@echo off
rem Re-open inside "cmd /k" so this window never closes by itself (you can always read any error).
if /i not "%~1"=="inner" (
  start "Fyno HR Automation" cmd /k ""%~f0" inner"
  exit /b
)
setlocal
title Fyno HR Automation
cd /d "%~dp0"
echo.
echo  ===== Fyno HR Automation =====
echo.

if not exist "%~dp0app.py" goto notextracted

rem ---- find Python 3.10+ ----
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul && set "PY=python"
if not defined PY goto nopython
echo  Using:
%PY% --version
echo.

rem ---- first run: create environment ----
if exist ".venv\Scripts\python.exe" goto haveenv
echo  [Setup 1 of 2] Creating a private Python environment...
%PY% -m venv .venv
if errorlevel 1 goto failed
:haveenv

rem ---- install / update libraries (quick when nothing changed) ----
if not exist ".venv\setup_done.txt" echo  [Setup 2 of 2] Installing libraries. First run only, needs internet, takes 1-3 minutes...
if exist ".venv\setup_done.txt" echo  Checking libraries...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 if not exist ".venv\setup_done.txt" goto failed
if errorlevel 1 echo  Could not check for library updates - starting anyway.
if not errorlevel 1 echo done> ".venv\setup_done.txt"
echo.

:start
rem ---- stop an older copy of the app that is still running (it would block this one) ----
set "OLDPID="
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:"127.0.0.1:5050 .*LISTENING" /c:"0.0.0.0:5050 .*LISTENING"') do set "OLDPID=%%p"
if defined OLDPID (
  echo  Another copy of the app is already running ^(process %OLDPID%^). Closing it so this version starts...
  taskkill /PID %OLDPID% /F >nul 2>nul
  timeout /t 2 /nobreak >nul
)
echo  Starting the app. Your browser opens by itself when it is ready (can take a minute).
echo  If it does not open, copy the "Running at" address shown below into Chrome or Edge.
echo  KEEP THIS WINDOW OPEN while you use the app. Close it to stop the app.
echo.
".venv\Scripts\python.exe" app.py
echo.
echo  The app has stopped. If you see an error above, take a screenshot of this window
echo  and send it to whoever supports the app.
echo  If it says the port 5050 is in use, close the other Fyno HR window first.
goto end

:notextracted
echo  ERROR: The app files were not found next to this .bat file.
echo  You are probably running it from inside the zip.
echo  Right-click the zip file, choose "Extract All...", open the extracted
echo  hr-automation folder and double-click run_windows.bat there.
goto end

:nopython
echo  ERROR: Python 3.10 or newer is not installed.
echo.
echo  1. Install Python from https://www.python.org/downloads/
echo  2. On the first installer screen TICK "Add python.exe to PATH".
echo  3. Run this file again.
echo.
start "" "https://www.python.org/downloads/"
goto end

:failed
echo.
echo  ERROR: Setup did not finish. Read the red/error lines above.
echo  Common causes: no internet, or an office proxy/firewall blocking pip.
echo  Fix the cause, delete the ".venv" folder here, and run this file again.

:end
echo.
pause
