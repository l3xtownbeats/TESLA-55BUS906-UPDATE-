# RAM Cleaner firmware payload

## Source and staged payload

APK source:
https://github.com/l3xtownbeats/RAM-Cleaner-7/blob/main/RAM%2BCleaner%2Bv2.0%2B%5BMOD%5D.apk

Source repository blob SHA: `e7bc68cf0f1ac3227561bd097b716560a98bf5fe`
GitHub-reported file size: 45,814 bytes

Staged path:
`firmware-overlay/RAMCleaner/RAMCleaner.apk` — payload только для provisioning ZIP, не для system/product image.

Staged Git blob SHA: `e7bc68cf0f1ac3227561bd097b716560a98bf5fe`
GitHub Actions SHA-256: `d128a09aad56b30e96dc86e508ea4e7212ba79320777149aa720b92ea4cbe275`

## Automated APK audit — 2026-12-07

GitHub Actions run 47849022887, job `validate-ram-cleaner-overlay`, completed successfully.

- ZIP integrity: passed; no corrupt entries
- Package: `com.booster.ram.ramcleaner` — exact match to package found in the TV audit
- versionCode: `1`
- versionName: `1.0`
- minSdkVersion: `16` (Android 4.1+)
- targetSdkVersion: `30`
- Native libraries: none listed in APK contents
- APK signature: verified using v1 (JAR) and v2
- One signer; certificate DN: `EMAILADDRESS=android@android.com, CN=Android, OU=Android, O=Android, L=Mountain View, ST=California, C=US`
- Certificate SHA-256: `a40da80a59d170caa950cf15c18c454d47a39b26989d8b640ecd745ba71bf5dc`
- Certificate SHA-1: `61ed377e85d386a8dfee6b864bd85b0bfaa5af81`
- Requested permissions: `android.permission.KILL_BACKGROUND_PROCESSES`, `android.permission.REAL_GET_TASKS`

The SHA-1 fingerprint corresponds to the generic AOSP `testkey`; AOSP documents testkey as the default Android build key for packages without a separately selected certificate. This is not evidence that the certificate matches the currently installed TESLA copy or the TV platform key. See:
- https://source.android.com/docs/core/ota/sign_builds
- https://github.com/kiyadesu/Android/blob/master/tools/signapk/testkey.x509.pem

## Integration gate — do not bypass

The TV audit identifies an existing installed package with the same package name. Its installed APK signing certificate has not been captured. Android package updates require compatible signing identity; `adb install -r` can only update it when the signer is compatible. Do not force-uninstall or replace an existing copy when Android reports a signature mismatch.

Android 10 defines `REAL_GET_TASKS` as a `signature|privileged` permission:
https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android10-release/core/res/AndroidManifest.xml

Consequently:
- Do not install this APK into `system/app`, `system/priv-app` or `product/app`; only install it through Package Manager into `/data/app` so the user can fully uninstall it.
- Do not add a `privapp-permissions` allowlist or grant hidden/privileged permissions.
- Do not re-sign, strip permissions, or alter the APK to force installation.
- Confirm the installed TESLA app's certificate, exact package state and permission grant before replacement.
- Test launch, remote-control navigation and cleaner behavior on the actual TV. Static APK validation does not prove runtime compatibility or useful RAM savings.
- Preserve user settings/data only through a verified package update with matching signing identity and a tested data migration.

The user requirement is to include RAM Cleaner by default, pin it first and preserve full user uninstall. The payload is supplied in the provisioning ZIP and the launcher script installs it as a normal `/data/app` package only on first setup. Actual installation and visual verification on the TV have not yet been performed. The APK is not integrated into a flashable firmware image.


## User uninstall behavior

The APK is not staged as a system package. The CleanYourTV provisioner installs it with `adb install -r` into `/data/app`, then stores `ram-cleaner-seeded` under `/sdcard/Android/data/com.gathin.tvhome/files/`. If the user later removes RAM Cleaner from Android Settings, rerunning the home-theme script sees the marker and respects the uninstall instead of restoring the app. CleanYourTV enumerates installed apps; when the pinned package is absent, it skips the favorite rather than showing a broken tile. This marker disappears only if CleanYourTV's own external data is cleared or the launcher is uninstalled.
