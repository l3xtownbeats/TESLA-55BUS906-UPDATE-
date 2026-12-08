# TESLA 55S906BUS Lite MAX — feasibility of a data-preserving firmware update

**Audit date:** 2026-12-08  
**Branch:** `lite-firmware-audit`  
**Source BIN SHA-256:** `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`  
**Decision:** `NO-GO / NOT FLASHABLE`

## 1. Work completed in this pass

- Rechecked GitHub Actions for commit `346f04d7ddf3ca0d52fe396b39396f6b52442d07`.
- `TESLA S906 firmware audit`, run `47964472986`, completed with conclusion `success`.
- `Validate GitHub Actions workflow YAML`, run `47964472960`, completed with conclusion `success`.
- Inspected the repository tree on `lite-firmware-audit` for installer/update/recovery/signing assets. The tracked tree contains the split firmware archive, audit scripts, policy, reports and post-boot provisioning sources; no tracked OEM private signing key or ready-made signed OTA payload was found by filename/extension review.
- Read `install-mode-policy.json` and `validate_install_modes.py`. The policy correctly leaves both modes disabled, keeps the update write-target list empty, and protects boot/security/factory/calibration partitions.
- Reconfirmed that the stock MStar script is destructive to userdata and rewrites GPT and critical partitions; it is not a valid data-preserving installer.

## 2. Source image facts

The source archive extraction and source hash were verified by CI. The extracted image is 2,583,703,552 bytes. The logical `system` and `vendor` partitions are inside `super`; their filesystem checks completed without reported errors in the read-only audit. The root `vbmeta` uses AVB 1.0 / `SHA256_RSA4096`, with chained descriptors for `recovery`, `vbmeta_system` and `oem`.

The AVB structure check with the embedded public key is not equivalent to proving that the television's bootloader trusts a modified image. The full chain verification was not completed because the required chain-partition inputs were not available in the audit. No OEM private signing key or approved custom update-verifier route has been established.

## 3. Why an installer cannot safely be generated yet

A data-preserving update requires all of the following, none of which can be replaced by simply writing a new `super.img`:

1. Exact read-only identification from the target TV: board revision, panel ID, bootloader/update version and live partition map.
2. Proof of the accepted OEM signing/update-verifier path for the exact target.
3. Verified backups of all relevant partitions and a tested restore route.
4. A fully understood write protocol with no GPT, userdata, boot-chain, factory or calibration writes.
5. Power-loss recovery and rollback testing on a spare board of the exact hardware revision.
6. Full functional testing of tuner/Live TV, HDMI/CEC/ARC, Wi-Fi, Bluetooth, audio, DRM, 4K/HDR, remote and standby/wake.

The stock USB script fails the data-preservation requirement because it executes `mmc rmgpt`, recreates `userdata`, and runs `mmc erase.p userdata`. Removing only the erase command would not make it safe because the GPT is still removed and recreated.

## 4. Allowed engineering path

Until the gates are closed, allowed work is limited to:
- read-only analysis and reproducible CI audits;
- reversible post-boot provisioning that does not alter HOME assignment or reinstall user apps;
- offline image staging explicitly labelled `NOT FLASHABLE`;
- improving tests, manifests, and release documentation.

No script may write partitions, bypass AVB/Secure Boot, alter rollback protection, or claim to be an installer. The existing policy is authoritative: `write_targets=[]`, `release_enabled=false`.

## 5. Release decision

**No modified firmware BIN, signed update payload, USB installer, or recovery-tested release is produced by this audit.** The CI success confirms the audit pipeline, not firmware readiness.

The next valid milestone is acquisition of read-only device identity/partition evidence and an OEM-approved update/signing route. If that route cannot be obtained, the project cannot honestly ship a flashable custom firmware for this locked boot chain; only a non-flashable provisioning package and research artifacts can be released.
