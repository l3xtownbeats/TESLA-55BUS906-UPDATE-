@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0DIAGNOSE_TESLA_S906_READ_ONLY.ps1" %*
if errorlevel 1 (
  echo.
  echo Read-only audit failed. Read the error above.
  pause
  exit /b 1
)
echo.
echo Audit completed. Share the generated folder only after reviewing its contents.
pause
