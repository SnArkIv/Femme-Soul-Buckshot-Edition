@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist "Local\ready.txt" (
 echo Already installed. Run Play.cmd or use Uninstall.cmd first.
 goto done
)
echo Femme Soul Buckshot Edition 1.1.1 - Preparing portable Python...
if not exist "Cache" mkdir "Cache"
if not exist "Cache\python.zip" (
 curl.exe -fL --retry 3 "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip" -o "Cache\python.part" || goto failed
 move /y "Cache\python.part" "Cache\python.zip" >nul || goto failed
)
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $hash=[Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes('Cache\python.zip')); if ([BitConverter]::ToString($hash).Replace('-','') -ne '009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b') {exit 1}" || goto failed
set "BOOT=Cache\python-%RANDOM%-%RANDOM%"
mkdir "%BOOT%" || goto failed
tar.exe -xf "Cache\python.zip" -C "%BOOT%" || goto failed
"%BOOT%\python.exe" -u -B setup.py
if errorlevel 1 goto failed
echo Ready. Start Steam and open Play.cmd.
:done
pause
exit /b 0
:failed
echo Install failed. Check the message above and README.md.
pause
exit /b 1
