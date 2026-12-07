# TESLA S906 — feature-preserving APK trim staging

**NOT A FLASHABLE UPDATE.**

The target is a functional-preserving light build for TESLA 55S906BUS / 9K53G / 55G7A / Android 10.

## Safe behavior

- Default mode is audit-only. No files change without `--apply`.
- The first pass is restricted to the four IDs in `trim-safe-package-ids.txt`.
- A direct package-name reference found in remaining system text/binary files blocks removal.
- All TV, hardware, voice, accessibility, Cast, remote, media, Bluetooth, setup, DRM, recovery and certification packages stay protected.
- The previous list of 44 items remains a candidate inventory; it is not a blanket deletion authorization.
- CastPlay/iCasting, Vendor Disclaimer and all 11 functional-test packages are held until feature-specific tests pass.
- `com.android.dynsystem` remains in the image; reversible ADB disable/enable scripts are separate.

## Files

- `FUNCTIONALITY_PRESERVATION_MATRIX_RU.md`: feature preservation and release gates.
- `trim-safe-package-ids.txt`: four first-pass candidates only.
- `tools/stage_trimmed_system.py`: fail-closed offline audit/staging tool.
- `DISABLE_DYN_SYSTEM.cmd` / `ENABLE_DYN_SYSTEM.cmd`: reversible user-0 toggle.

## Critical limitation

The script modifies only a disposable extracted system filesystem when explicitly called with `--apply`. It does not rebuild `super.bin`, MStar BIN, AVB/vbmeta or signatures, does not touch userdata, and does not create a USB UPDATE. The stock update script's userdata erase and OEM Secure Boot/AVB trust issues remain release blockers.

Do not flash the staged logical system image.
