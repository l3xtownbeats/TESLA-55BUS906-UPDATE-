#!/usr/bin/env python3
"""Regression tests for the fail-closed read-only APK dependency scanner."""
from __future__ import annotations

import importlib.util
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
                MODULE.contains_any_in_archive(apk, [b"com.netflix.ninja"])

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


class ReportFormattingTests(unittest.TestCase):
    def test_report_uses_actual_newline_separators(self):
        self.assertEqual(
            MODULE.format_reference_report(["header", "row one", "row two"]),
            "header\nrow one\nrow two",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
