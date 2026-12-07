# RAM Cleaner firmware payload

APK source:
https://github.com/l3xtownbeats/RAM-Cleaner-7/blob/main/RAM%2BCleaner%2Bv2.0%2B%5BMOD%5D.apk

Source repository blob SHA: e7bc68cf0f1ac3227561bd097b716560a98bf5fe
GitHub-reported file size: 45,814 bytes
Staged APK blob SHA: e7bc68cf0f1ac3227561bd097b716560a98bf5fe

Staging path:
`firmware-overlay/system/app/RAMCleaner/RAMCleaner.apk`

Package identity expected from the existing TV audit:
`com.booster.ram.ramcleaner`

Install class: regular system app under `system/app`, not privileged.
Do not place under `system/priv-app`; do not grant privileged permissions; do not alter the APK signature.

Before image integration, validate APK manifest/package/version/SDK/permissions/native libraries, calculate SHA-256, check package collision against stock, and verify Android 10 compatibility. Test app launch and remote-control navigation on the exact TESLA 55S906BUS firmware.

Presence in this overlay is not proof that a flashable firmware image has been built.
