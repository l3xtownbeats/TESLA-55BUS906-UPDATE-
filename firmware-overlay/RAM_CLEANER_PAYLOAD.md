# RAM Cleaner firmware payload

## Source and staged payload

APK source:
https://github.com/l3xtownbeats/RAM-Cleaner-7/blob/main/RAM%2BCleaner%2Bv2.0%2B%5BMOD%5D.apk

Source repository blob SHA: `e7bc68cf0f1ac3227561bd097b716560a98bf5fe`
GitHub-reported file size: 45,814 bytes

Staged path:
`firmware-overlay/system/app/RAMCleaner/RAMCleaner.apk`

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

The TV audit identifies an existing installed package with the same package name. Its installed APK signing certificate has not been captured. Android package updates require compatible signing identity; do not overwrite or replace the current installed app until its certificate fingerprint is compared against the staged APK.

Android 10 defines `REAL_GET_TASKS` as a `signature|privileged` permission:
https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android10-release/core/res/AndroidManifest.xml

Consequently:
- Keep this APK as a regular, non-privileged app candidate; do not move it to `system/priv-app`.
- Do not add a `privapp-permissions` allowlist or grant hidden/privileged permissions.
- Do not re-sign, strip permissions, or alter the APK to force installation.
- Confirm the installed TESLA app's certificate, exact package state and permission grant before replacement.
- Test launch, remote-control navigation and cleaner behavior on the actual TV. Static APK validation does not prove runtime compatibility or useful RAM savings.
- Preserve user settings/data only through a verified package update with matching signing identity and a tested data migration.

The user requirement is to retain RAM Cleaner and place its launcher tile first. The APK has been staged and statically audited; it has not yet been installed on the TV or incorporated into a flashable image.
