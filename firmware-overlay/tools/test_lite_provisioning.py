#!/usr/bin/env python3
"""Static regression tests for the reversible TESLA S906 post-boot helper."""
from pathlib import Path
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
            r"\b(fastboot|flash|erase|format|dd\s+if=|mmc\s+(?:write|erase|rmgpt)|"
            r"avbctl|setenforce)\b",
            re.IGNORECASE,
        )
        self.assertIsNone(forbidden.search(self.script))

    def test_documentation_labels_bundle_correctly(self):
        self.assertIn("NOT FLASHABLE", self.readme)
        self.assertIn("dry-run", self.readme.lower())
        self.assertIn("-Apply", self.readme)
        self.assertIn("-RestoreFrom", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
