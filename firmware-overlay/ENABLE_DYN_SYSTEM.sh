#!/usr/bin/env sh
set -eu
command -v adb >/dev/null 2>&1 || { echo "adb not found in PATH" >&2; exit 1; }
adb devices
adb shell pm enable --user 0 com.android.dynsystem
echo "com.android.dynsystem enabled for user 0."
