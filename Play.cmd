@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist "Local\ready.txt" (
 echo Run Install.cmd first.
 pause
 exit /b 1
)
set "SteamAppId=2835570"
cd /d Local || exit /b 1
start "" "Buckshot Roulette.exe"
