# TESLA S906 — RAM Cleaner first-tile layout

This package matches the reference screenshot Screenshot_2026-11-28_222216.png.

- RAM Cleaner (com.booster.ram.ramcleaner) is the first tile, row 1 / column 1.
- One plain app grid; no separate dock band.
- Six columns.
- App names visible below all tiles.
- Greeting, clock, Inputs, Wi-Fi and Settings controls are not disabled by this theme.

## Apply on the TV

1. Enable ADB debugging on the TV.
2. Connect by USB or run adb connect TV_IP:5555 from a PC on the same network.
3. Install Android SDK Platform-Tools and ensure adb is in PATH.
4. Run APPLY_TESLA_HOME_THEME.cmd, or:
   powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_HOME_THEME.ps1
5. With multiple ADB devices, pass -Serial DEVICE_ID.

The script checks that com.gathin.tvhome is installed and exposes the CleanYourTV ThemeProvider. It aborts instead of replacing an absent launcher. It backs up a readable existing external config.json, writes the theme and theme_revision through the documented provider, reads the JSON back, and restarts the existing launcher.

If RAM Cleaner is missing, the script installs the supplied audited APK as a normal user app. If it is already installed, its package and data are left untouched. In a future fully repacked system image, the staged system/app copy would provide system-app placement. The script does not install or replace the launcher APK, change the HOME default, disable Google TV, or alter TV/HDMI services.

## Important compatibility notes

- The audited stock update image contains com.google.android.tvlauncher, not com.gathin.tvhome. The live-device audit records com.gathin.tvhome/.MainActivity as the active Home layer. CleanYourTV is therefore likely outside system/vendor in the live TV data partition; that is an inference. The installer refuses to replace it.
- CleanYourTV invalidates its old manual order if dock_apps changes. RAM Cleaner is pinned first; the exact ordering of every other app from the screenshot cannot be reconstructed from the screenshot alone.
- A theme-signature change clears selected launcher preferences: columns, animations, advanced effects, rows below dock, wallpaper choice, dock opacity and clock format. This configuration sets columns to 6 and labels visible. Other cleared choices fall back to built-in CleanYourTV defaults. Back up these settings separately when they must be preserved.
- A successful write is not visual proof. Confirm that the TV shows Очистка памяти in the top-left tile after restart.

## Configuration

~~~json
{
  "dock_apps": ["com.booster.ram.ramcleaner"],
  "dock_row": false,
  "columns": 6,
  "always_show_names": true
}
~~~
