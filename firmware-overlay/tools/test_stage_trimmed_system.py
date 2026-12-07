#!/usr/bin/env python3
"""Regression tests for the fail-closed read-only APK dependency scanner."""
from __future__ import annotations

import importlib.util
import unittest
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


class ReportFormattingTests(unittest.TestCase):
    def test_report_uses_actual_newline_separators(self):
        self.assertEqual(
            MODULE.format_reference_report(["header", "row one", "row two"]),
            "header\nrow one\nrow two",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
