@echo off
REM ============================================================
REM  start_map.bat
REM  IS 467 - Emergency Services & Pharmacy Coverage Buffer System
REM
REM  Just double-click this file. It will:
REM    1. check whether the Flask server is already running,
REM    2. start it in its own small window if it is not,
REM    3. open http://127.0.0.1:5000 in your default browser.
REM
REM  To stop the server, close the "GIS Map Server" window
REM  (or press Ctrl+C inside it).
REM ============================================================

setlocal

REM Work in the folder where this file lives, no matter where it is
REM started from (Desktop shortcut, file explorer, etc.)
cd /d "%~dp0"

REM ---------- 1) Is the server already running? ----------
REM curl.exe ships with Windows 10/11. A quick request tells us if
REM port 5000 is answering. -m 2 = give up after 2 seconds.
curl.exe -s -o nul -m 2 http://127.0.0.1:5000/
if %errorlevel%==0 (
    echo The map server is already running.
    goto open_browser
)

REM ---------- 2) Start the server in a separate window ----------
echo Starting the map server...
start "GIS Map Server" /min cmd /k python app.py

REM ---------- 3) Wait up to 30 seconds for it to answer ----------
set /a tries=0

:wait_loop
set /a tries+=1
REM ping is used as a 1-second sleep: "timeout" needs a real console
REM and fails when the script is started without one.
ping -n 2 127.0.0.1 >nul
curl.exe -s -o nul -m 2 http://127.0.0.1:5000/
if %errorlevel%==0 goto open_browser
if %tries% lss 30 goto wait_loop

echo.
echo The server did not start within 30 seconds.
echo Open the "GIS Map Server" window to read the error message,
echo or run "python app.py" in a terminal to see it here.
echo.
pause
exit /b 1

REM ---------- 4) Open the map ----------
:open_browser
echo Opening the map in your browser...
start "" http://127.0.0.1:5000
exit /b 0
