# TESLA S906 — APK trim staging (NOT A FLASHABLE UPDATE)

This package is an offline staging result for the Tesla 55S906BUS / 9K53G / 55G7A Android 10 firmware.

## Scope of the trim

The staging workflow verifies the package identity and exact source APK byte size before deleting the package directory for each of the 44 explicitly approved entries in:

- \`remove_after_dependency_audit\` (33 packages)
- \`remove_after_functional_tests\` (11 packages)

The workflow retains the original MStar BIN, \`super.bin\`, \`vendor.img\`, boot chain, vbmeta, recovery, TV input, Bluetooth framework, codecs, DRM, tuner, panel configuration and factory data. It does not erase or modify userdata.

\`com.android.dynsystem\` is NOT removed. It remains in the staged system image. The separate \`DISABLE_DYN_SYSTEM.cmd\` performs a reversible Package Manager disable on a connected TV via ADB. \`ENABLE_DYN_SYSTEM.cmd\` reverses it.

## Critical limitation

\`system.trimmed.UNSIGNED_STAGING_ONLY_DO_NOT_FLASH.img\` is a standalone modified logical system partition used for validation and subsequent integration work. It is not a complete \`super.img\`, MStar BIN, signed image, recovery package or USB UPDATE. Do not write it to the TV.

The stock MStar update script has a userdata erase operation, and OEM Secure Boot / AVB signing trust has not been resolved. No claim is made that this staging image can boot or be accepted by the TV.

## Audit files

- \`TRIM_SUMMARY.json\`: exact staging totals.
- \`REMOVED_PACKAGES.json\`: package identities, APK hashes, and per-directory totals.
- \`DELETED_FILES_SHA256.tsv\`: byte counts and SHA-256 for all deleted files.
- \`REMAINING_APK_INVENTORY.tsv\`: APK inventory after trimming.
- \`TEXT_REFERENCE_REVIEW.tsv\`: residual text-file references requiring review.
- \`e2fsck-after.txt\`: read-only filesystem consistency result.
- \`SHA256SUMS.txt\`: hashes of staged outputs.

The original source firmware remains unchanged in the repository and in the workflow checkout.
