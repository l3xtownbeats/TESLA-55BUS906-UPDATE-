@echo off
setlocal
echo BLOCKED: com.android.dynsystem is a protected Android Dynamic System Updates component.
echo This legacy helper is intentionally disabled for TESLA S906 LITE MAX.
echo Do not disable or remove this package: update and recovery dependencies have not been proven absent.
echo No ADB command was executed. No device state was changed.
exit /b 2
