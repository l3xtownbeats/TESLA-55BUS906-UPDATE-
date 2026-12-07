# TESLA S906 — read-only diagnostics

This is a non-destructive ADB inventory tool for the already-running TESLA 55S906BUS.

## What it reads

- Android user ID and non-unique device/build properties (brand, model, product, hardware, Android version/build)
- Current HOME resolver
- Installed package IDs, APK paths, third-party/system classification
- Disabled package IDs for the active Android user
- CleanYourTV and Android TV Home installation/disabled state
- RAM summary from /proc/meminfo and free space for /data

## What it never does

- Does not install, update, uninstall, enable or disable APKs/packages
- Does not modify HOME or Android TV Home
- Does not write to the TV or reboot it
- Does not read Wi-Fi passwords/SSIDs, accounts, browser data, app databases or personal files
- Does not save the ADB serial number

## Run

1. Enable USB debugging on the TV (or use an already authorized ADB-over-network connection).
2. Connect the TV to Windows and accept its ADB authorization prompt.
3. Run `DIAGNOSE_TESLA_S906_READ_ONLY.cmd`.
4. The script creates a timestamped `TESLA-S906-ReadOnly-Audit-*` folder beside itself with `report.json`, `packages.csv`, `packages.txt`, and `data-filesystem.txt`.

If multiple ADB devices are connected, call the PowerShell script with `-Serial DEVICE_ID`. Review the generated files before sharing them.
