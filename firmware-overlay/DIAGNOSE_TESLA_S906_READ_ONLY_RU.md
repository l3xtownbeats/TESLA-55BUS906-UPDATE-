# TESLA S906 — read-only diagnostics

This is a non-destructive ADB inventory tool for the already-running TESLA 55S906BUS.

## What it reads

- Android user ID and non-unique device/build properties (brand, model, product, hardware, Android version/build)
- Current HOME resolver
- Package IDs and APK paths registered with PackageManager, including packages uninstalled for the active Android user (`pm list packages -u`)
- Per-package `InstalledForUser`, `RemovedForUser` and `DisabledForUser` state
- A separate `removed-packages.csv` containing package IDs uninstalled for the current Android user
- Third-party/system classification
- CleanYourTV and Android TV Home installation/disabled state
- RAM summary from `/proc/meminfo` and free space for `/data`

## Why the removed-package snapshot matters

A future system-image update must not silently restore the 36 applications already removed from the live TV. This diagnostic records PackageManager's per-user state before any update. The CSV is a baseline for comparison after a data-preserving update; it does not uninstall, enable, disable or restore anything.

`pm list packages -u` reports packages still known to PackageManager but uninstalled for the selected Android user. If an app was physically removed from the image or its package record was purged, it cannot appear in this list; compare with the device's historical app list when available.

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
4. The script creates a timestamped `TESLA-S906-ReadOnly-Audit-*` folder beside itself with `report.json`, `packages.csv`, `packages.txt`, `removed-packages.csv`, and `data-filesystem.txt`.

If multiple ADB devices are connected, call the PowerShell script with `-Serial DEVICE_ID`. Review the generated files before sharing them.
