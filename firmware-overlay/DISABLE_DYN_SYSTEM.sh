#!/usr/bin/env sh
set -eu
command -v adb >/dev/null 2>&1 || { echo "adb not found in PATH" >&2; exit 1; }
adb devices
adb shell pm path com.android.dynsystem
adb shell pm disable-user --user 0 com.android.dynsystem
adb shell pm list packages -d | grep -F 'com.android.dynsystem'
echo "com.android.dynsystem disabled for user 0 (reversible)."
