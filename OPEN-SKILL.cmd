@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\start.ps1" -OpenCode
if errorlevel 1 (
  echo Installation or analysis failed. See the message above.
  pause
  exit /b 1
)
pause
