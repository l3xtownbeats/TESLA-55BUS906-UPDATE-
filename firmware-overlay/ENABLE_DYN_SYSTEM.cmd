@echo off
setlocal
where adb >nul 2>nul
if errorlevel 1 (
  echo ERROR: Android Platform Tools adb.exe not found in PATH.
  exit /b 1
)
adb devices
adb shell pm enable --user 0 com.android.dynsystem
if errorlevel 1 (
  echo ERROR: Could not re-enable com.android.dynsystem.
  exit /b 2
)
echo Dynamic System Updates is enabled again.
