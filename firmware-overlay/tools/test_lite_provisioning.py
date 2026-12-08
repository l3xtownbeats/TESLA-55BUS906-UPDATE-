#!/usr/bin/env python3
"""Static regression tests for the reversible TESLA S906 post-boot helper."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "APPLY_TESLA_S906_LITE_DEFAULTS.ps1"
README = ROOT / "LITE_PROVISIONING_README_RU.md"


class ProvisioningSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = SCRIPT.read_text(encoding="utf-8")
        cls.readme = README.read_text(encoding="utf-8")

    def test_apply_is_explicit_and_dry_run_is_default(self):
        self.assertIn("[switch]$Apply", self.script)
        self.assertIn("if (-not $Apply)", self.script)
        self.assertIn("DRY RUN ONLY", self.script)

    def test_exact_device_identity_is_required(self):
        for token in (
            "ro.build.version.sdk",
            "ro.product.brand",
            "ro.product.model",
            "ro.build.fingerprint",
            'if ($api -ne "29")',
            "if ($brand -notmatch",
            "if ($model -notmatch",
            "$fingerprint -cne $ExpectedFingerprint",
        ):
            self.assertIn(token, self.script)

    def test_only_three_global_animation_settings_are_written(self):
        expected = {
            "window_animation_scale",
            "transition_animation_scale",
            "animator_duration_scale",
        }
        found = set(re.findall(r'"([a-z_]+_scale)"', self.script))
        self.assertEqual(found, expected)
        self.assertIn('$TargetValue = "0.5"', self.script)
        self.assertIn('"settings", "put", "global"', self.script)

    def test_backup_precedes_any_write_and_restore_is_identity_bound(self):
        backup = self.script.index("Set-Content -LiteralPath $backupPath")
        write = self.script.index('"settings", "put", "global"', backup)
        self.assertLess(backup, write)
        self.assertIn("$backup.serial -ne $script:SelectedSerial", self.script)
        self.assertIn("$backup.fingerprint -cne $ExpectedFingerprint", self.script)
        self.assertIn("[string]$backup.settings.$key", self.script)

    def test_readback_and_rollback_are_present(self):
        self.assertIn("Read-back failed", self.script)
        self.assertIn("Rolling back all three settings", self.script)
        self.assertIn("Rollback verification failed", self.script)
        self.assertIn("Restore completed and verified", self.script)

    def test_no_firmware_or_partition_write_commands(self):
        forbidden = re.compile(
            r"(?im)^\s*(?:&\s*)?(?:fastboot|flash|erase|format|dd|mmc|avbctl|setenforce)\b",
            re.IGNORECASE,
        )
        self.assertIsNone(forbidden.search(self.script))

    def test_documentation_labels_bundle_correctly(self):
        self.assertIn("NOT FLASHABLE", self.readme)
        self.assertIn("dry-run", self.readme.lower())
        self.assertIn("-Apply", self.readme)
        self.assertIn("-RestoreFrom", self.readme)

    def test_package_disable_helper_is_opt_in_and_identity_gated(self):
        helper_path = ROOT / "APPLY_APPROVED_APP_DISABLE_POLICY.ps1"
        helper = helper_path.read_text(encoding="utf-8")
        self.assertIn("[switch]$Apply", helper)
        self.assertIn("if (-not $Apply)", helper)
        self.assertIn('if ($api -ne "29")', helper)
        self.assertIn("$fingerprint -cne $expectedFingerprint", helper)
        identity_gate = helper.index("$fingerprint -cne $expectedFingerprint")
        first_disable = helper.index('"disable-user"')
        self.assertLess(identity_gate, first_disable)
        self.assertIn("$ConfirmInitialSetupComplete", helper)
        self.assertIn("$ConfirmLiveTvPassed", helper)

    def test_package_disable_helper_never_uninstalls_or_installs_packages(self):
        helper = (ROOT / "APPLY_APPROVED_APP_DISABLE_POLICY.ps1").read_text(encoding="utf-8")
        self.assertIn('"disable-user"', helper)
        forbidden = re.compile(r'(?im)^\\s*(?:&\\s*)?adb\\b.*\\b(uninstall|install|clear|remove)\\b')
        self.assertIsNone(forbidden.search(helper))
        self.assertNotIn('"uninstall"', helper)
        self.assertNotIn('"install"', helper)

    def test_package_policy_protects_core_services_and_backup(self):
        policy = json.loads((ROOT / "app-disable-policy.json").read_text(encoding="utf-8"))
        protected = {item["package"] for item in policy["protected_untouched"]}
        keep = {item["package"] for item in policy["keep_enabled"]}
        candidates = {
            item["package"] for item in policy["disable_reversibly"] + policy["disable_after_tests"]
        }
        self.assertTrue({
            "com.google.android.katniss",
            "com.google.android.tts",
            "com.google.android.marvin.talkback",
            "com.android.dynsystem",
        }.issubset(protected))
        self.assertTrue({
            "com.android.localtransport",
            "com.android.sharedstoragebackup",
        }.issubset(keep))
        self.assertTrue(protected.isdisjoint(candidates))
        self.assertTrue(keep.isdisjoint(candidates))
        self.assertTrue(policy["apply_safety"]["do_not_run_as_firmware_install_step"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
