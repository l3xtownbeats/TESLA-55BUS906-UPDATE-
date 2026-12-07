@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0APPLY_TESLA_HOME_THEME.ps1" %*
if errorlevel 1 (
  echo.
  echo Theme was not fully applied. Read the error above.
  pause
  exit /b 1
)
echo.
pause
