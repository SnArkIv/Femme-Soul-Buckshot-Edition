@echo off
setlocal
cd /d "%~dp0" || exit /b 1
echo Close the game. This removes Local and Cache in this folder.
choice /C YN /M "Remove the local mod and downloaded tools?"
if errorlevel 2 exit /b 0
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; foreach($name in 'Local','Cache'){if(Test-Path -LiteralPath $name){$dir=Get-Item -LiteralPath $name; if($dir.Parent.FullName -ne (Get-Location).Path -or $dir.Attributes.HasFlag([IO.FileAttributes]::ReparsePoint)){throw 'Unexpected folder'}; if($name -eq 'Local' -and (Get-Content -LiteralPath 'Local\ready.txt' -Raw) -ne 'FemmeSoule-1.0.0'){throw 'Unknown installation'}; if($name -eq 'Cache' -and !(Test-Path -LiteralPath 'Cache\python.zip')){throw 'Unknown cache'}; Remove-Item -LiteralPath $dir.FullName -Recurse -Force}}"
pause
