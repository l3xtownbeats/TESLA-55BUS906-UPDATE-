@echo off
setlocal
where adb >nul 2>nul
if errorlevel 1 (
  echo ERROR: Android Platform Tools adb.exe not found in PATH.
  exit /b 1
)
echo Connected Android TV must have USB debugging enabled.
adb devices
echo.
adb shell pm path com.android.dynsystem
if errorlevel 1 (
  echo ERROR: com.android.dynsystem is not available on the connected device.
  exit /b 2
)
adb shell pm disable-user --user 0 com.android.dynsystem
if errorlevel 1 (
  echo ERROR: Package Manager could not disable com.android.dynsystem.
  exit /b 3
)
echo.
echo Verification:
adb shell pm list packages -d | findstr /i "com.android.dynsystem"
echo.
echo Dynamic System Updates was disabled for user 0. This is reversible.
