#!/usr/bin/env python3
"""Regression tests for the fail-closed read-only APK dependency scanner."""
from __future__ import annotations

import importlib.util
import json
import unittest
import tempfile
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("stage_trimmed_system.py")
SPEC = importlib.util.spec_from_file_location("stage_trimmed_system", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class DexEntryPatternTests(unittest.TestCase):
    def test_primary_and_multidex_entries_match(self):
        for name in ("classes.dex", "classes2.dex", "classes9.dex",
                     "classes10.dex", "classes21.dex",
                     "nested/path/classes.dex", "nested/classes10.dex"):
            with self.subTest(name=name):
                self.assertIsNotNone(MODULE.DEX_ENTRY_RE.fullmatch(name))

    def test_non_dex_and_invalid_numbering_do_not_match(self):
        for name in ("classes1.dex", "classes0.dex", "classes.dex.bak",
                     "notclasses.dex", "classes10.odex"):
            with self.subTest(name=name):
                self.assertIsNone(MODULE.DEX_ENTRY_RE.fullmatch(name))


class ArchiveReferenceTests(unittest.TestCase):
    def test_invalid_archive_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            apk = Path(temp) / "broken.apk"
            apk.write_bytes(b"not a zip archive")
            with self.assertRaises(RuntimeError):
                MODULE.scan_package_file(apk, [b"com.netflix.ninja"])

    def test_compressed_apk_members_are_scanned(self):
        with tempfile.TemporaryDirectory() as temp:
            apk = Path(temp) / "sample.apk"
            with zipfile.ZipFile(apk, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("classes.dex", b"prefix Lcom/netflix/ninja/SomeClass; suffix")
                archive.writestr("res/raw/config.txt", b"com.amazon.amazonvideo.livingroom")
            found = MODULE.contains_any_in_archive(
                apk,
                [b"com.netflix.ninja", b"com.amazon.amazonvideo.livingroom",
                 b"com.google.android.youtube.tv"],
            )
            self.assertEqual(found, [b"com.amazon.amazonvideo.livingroom", b"com.netflix.ninja"])


class ManifestPathResolutionTests(unittest.TestCase):
    def test_resolves_inventory_path_from_system_as_root(self):
        with tempfile.TemporaryDirectory() as temp:
            mount = Path(temp) / "mount"
            system = mount / "system"
            target = system / "app" / "PrimeVideo" / "PrimeVideo.apk"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"apk")
            resolved = MODULE.resolve_manifest_apk_path(
                mount, system, "system/app/PrimeVideo/PrimeVideo.apk"
            )
            self.assertEqual(resolved, target)

    def test_resolves_inventory_path_with_system_prefix_inside_partition(self):
        with tempfile.TemporaryDirectory() as temp:
            mount = Path(temp) / "mount"
            system = mount / "system"
            target = system / "system" / "app" / "PrimeVideo" / "PrimeVideo.apk"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"apk")
            resolved = MODULE.resolve_manifest_apk_path(
                mount, system, "system/app/PrimeVideo/PrimeVideo.apk"
            )
            self.assertEqual(resolved, target)

    def test_ambiguous_path_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            mount = Path(temp) / "mount"
            system = mount / "system"
            first = system / "system/app/PrimeVideo/PrimeVideo.apk"
            second = system / "app/PrimeVideo/PrimeVideo.apk"
            first.parent.mkdir(parents=True)
            second.parent.mkdir(parents=True)
            first.write_bytes(b"one")
            second.write_bytes(b"two")
            with self.assertRaises(RuntimeError):
                MODULE.resolve_manifest_apk_path(
                    mount, system, "system/app/PrimeVideo/PrimeVideo.apk"
                )


class AndroidAbsoluteSymlinkTests(unittest.TestCase):
    def test_absolute_android_symlink_is_rebased_inside_image(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "system"
            target = root / "system" / "product" / "app" / "Example" / "Example.apk"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"apk")
            (root / "product").symlink_to("/system/product")
            resolved = MODULE.safe_join(root, "product/app/Example/Example.apk")
            self.assertEqual(resolved, target)
            self.assertTrue(resolved.is_file())

    def test_symlink_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "system"
            root.mkdir()
            (root / "outside").symlink_to("../../etc")
            with self.assertRaises(RuntimeError):
                MODULE.safe_join(root, "outside/passwd")

    def test_symlink_loop_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "system"
            root.mkdir()
            (root / "a").symlink_to("b")
            (root / "b").symlink_to("a")
            with self.assertRaises(RuntimeError):
                MODULE.safe_join(root, "a/file")


class ReportFormattingTests(unittest.TestCase):
    def test_report_uses_actual_newline_separators(self):
        self.assertEqual(
            MODULE.format_reference_report(["header", "row one", "row two"]),
            "header\nrow one\nrow two",
        )


class ApprovedScopeProtectionTests(unittest.TestCase):
    def test_owner_approved_static_targets_are_not_protected(self):
        manifest_path = SCRIPT.parents[1] / "apk-cleanup-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        static = set(manifest["remove_after_dependency_audit"])
        self.assertEqual(len(static), 29)
        self.assertFalse(static & MODULE.PROTECTED_PACKAGES)

    def test_functional_targets_remain_protected_until_device_tests(self):
        manifest_path = SCRIPT.parents[1] / "apk-cleanup-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        functional = set(manifest["remove_after_functional_tests"])
        self.assertEqual(len(functional), 4)
        self.assertTrue(functional <= MODULE.PROTECTED_PACKAGES)


if __name__ == "__main__":
    unittest.main(verbosity=2)
