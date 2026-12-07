#!/usr/bin/env python3
"""Stage an offline APK trim in a copied Android system logical partition.

This script never edits the source MStar BIN or super image. It removes only
package directories enumerated in apk-cleanup-manifest.json, after checking
the APK package identity and exact source byte totals.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

EXPECTED_PACKAGES = 44
EXPECTED_APK_BYTES = 637_609_802
PROTECTED_CORE = {
    "com.android.tv.settings",
    "com.android.systemui",
    "com.smartdevice.livetv",
    "com.mediatek.tvinput",
    "com.google.android.gms",
    "com.android.vending",
}
KEEP_DYNSYSTEM = "com.android.dynsystem"
SCAN_SUFFIXES = {
    ".xml", ".rc", ".conf", ".cfg", ".prop", ".json", ".ini",
    ".kl", ".txt", ".sh", ".mk", ".bp",
}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def pkg_from_aapt(apk: Path) -> str:
    result = subprocess.run(
        ["aapt", "dump", "badging", str(apk)],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    match = re.search(r"^package: name='([^']+)'", result.stdout, re.M)
    if not match:
        raise RuntimeError(f"Cannot read package identity: {apk}")
    return match.group(1)

def safe_target(mount: Path, relative: str) -> Path:
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise RuntimeError(f"Unsafe manifest path: {relative}")
    target = mount / rel
    root = mount.resolve()
    resolved = target.resolve()
    if not resolved.is_relative_to(root):
        raise RuntimeError(f"Package path escapes system mount: {relative}")
    return target

def walk_files(directory: Path):
    for base, dirs, files in os.walk(directory, followlinks=False):
        dirs.sort()
        files.sort()
        for name in files:
            p = Path(base) / name
            if p.is_file() and not p.is_symlink():
                yield p

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mount", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--report-dir", required=True, type=Path)
    args = parser.parse_args()

    mount = args.mount.resolve()
    report = args.report_dir.resolve()
    report.mkdir(parents=True, exist_ok=True)
    if not (mount / "system").is_dir():
        raise RuntimeError(f"Expected system-as-root directory at {mount / 'system'}")

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    audit = data["measured_apk_size_audit"]
    entries = {}
    for group_name in ("remove_after_dependency_audit", "remove_after_functional_tests"):
        group = audit[group_name]["packages"]
        for package, record in group.items():
            if package in entries:
                raise RuntimeError(f"Duplicate package in removal groups: {package}")
            entries[package] = record

    total_expected = sum(int(v["size_bytes"]) for v in entries.values())
    if len(entries) != EXPECTED_PACKAGES or total_expected != EXPECTED_APK_BYTES:
        raise RuntimeError(
            f"Manifest mismatch: packages={len(entries)} bytes={total_expected}"
        )

    print(f"Preflight: {len(entries)} packages, {total_expected} APK bytes")
    targets = []
    directories = set()
    for package, record in entries.items():
        relative = record["path"]
        apk = safe_target(mount, relative)
        if not apk.is_file():
            raise RuntimeError(f"Missing target APK for {package}: {relative}")
        actual_package = pkg_from_aapt(apk)
        if actual_package != package:
            raise RuntimeError(
                f"Package mismatch: expected {package}, got {actual_package} at {relative}"
            )
        actual_size = apk.stat().st_size
        expected_size = int(record["size_bytes"])
        if actual_size != expected_size:
            raise RuntimeError(
                f"Size mismatch for {package}: {actual_size} != {expected_size}"
            )
        directory = apk.parent
        if directory in directories:
            raise RuntimeError(f"Two candidate APKs share the same directory: {directory}")
        directories.add(directory)
        targets.append((package, apk, directory, actual_size, sha256(apk)))

    # Verify a critical system set before changing anything.
    existing_packages = set()
    for apk in (mount / "system").rglob("*.apk"):
        try:
            existing_packages.add(pkg_from_aapt(apk))
        except Exception:
            pass
    missing_core = sorted(PROTECTED_CORE - existing_packages)
    if missing_core:
        raise RuntimeError(f"Protected core APKs missing before trim: {missing_core}")
    if KEEP_DYNSYSTEM not in existing_packages:
        raise RuntimeError("Dynamic System Updates APK is not present before trim")

    # Record every file in every target directory before deletion.
    file_records = []
    package_records = []
    for package, apk, directory, apk_size, apk_hash in targets:
        files = list(walk_files(directory))
        directory_bytes = sum(p.stat().st_size for p in files)
        package_records.append({
            "package": package,
            "apk_path": str(apk.relative_to(mount)),
            "apk_bytes": apk_size,
            "apk_sha256": apk_hash,
            "directory": str(directory.relative_to(mount)),
            "directory_file_count": len(files),
            "directory_file_bytes": directory_bytes,
        })
        for path in files:
            file_records.append({
                "package": package,
                "path": str(path.relative_to(mount)),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })

    # Ensure no target directory contains or is contained by another target.
    ordered = sorted(directories, key=lambda p: len(p.parts))
    for i, current in enumerate(ordered):
        for other in ordered[i + 1:]:
            if current == other or current in other.parents:
                raise RuntimeError(f"Overlapping deletion directories: {current} and {other}")

    (report / "REMOVED_PACKAGES.json").write_text(
        json.dumps({
            "source_bin_sha256": data["source_bin_sha256"],
            "removed_package_count": len(package_records),
            "removed_apk_bytes": total_expected,
            "removed_packages": package_records,
            "dynsystem_action": "kept in system image; disabled reversibly by ADB post-boot script",
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    with (report / "DELETED_FILES_SHA256.tsv").open("w", encoding="utf-8") as f:
        f.write("package\tpath\tbytes\tsha256\n")
        for r in sorted(file_records, key=lambda x: (x["package"], x["path"])):
            f.write(f"{r['package']}\t{r['path']}\t{r['bytes']}\t{r['sha256']}\n")

    usage_before = shutil.disk_usage(mount)
    # Delete only the 44 verified package directories.
    for package, apk, directory, apk_size, apk_hash in targets:
        shutil.rmtree(directory)

    # Re-enumerate APKs and confirm exact removals, protected core, and dynsystem.
    remaining = {}
    for apk in (mount / "system").rglob("*.apk"):
        try:
            package = pkg_from_aapt(apk)
        except Exception:
            continue
        remaining.setdefault(package, []).append(apk)
    leftovers = sorted(set(entries) & set(remaining))
    if leftovers:
        raise RuntimeError(f"Removed packages still present after trim: {leftovers}")
    missing_core = sorted(PROTECTED_CORE - set(remaining))
    if missing_core:
        raise RuntimeError(f"Protected core APKs missing after trim: {missing_core}")
    if KEEP_DYNSYSTEM not in remaining:
        raise RuntimeError("Dynamic System Updates package was accidentally removed")

    with (report / "REMAINING_APK_INVENTORY.tsv").open("w", encoding="utf-8") as f:
        f.write("package\tpath\tbytes\tsha256\n")
        for package in sorted(remaining):
            for apk in sorted(remaining[package]):
                f.write(
                    f"{package}\t{apk.relative_to(mount)}\t{apk.stat().st_size}\t{sha256(apk)}\n"
                )

    # Read-only scan for leftover textual references to removed package IDs.
    references = []
    package_ids = set(entries)
    for path in (mount / "system").rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        try:
            if path.stat().st_size > 16 * 1024 * 1024:
                continue
            content = path.read_bytes()
        except OSError:
            continue
        for package in package_ids:
            needle = package.encode("utf-8")
            if needle in content:
                references.append((package, str(path.relative_to(mount))))
    with (report / "TEXT_REFERENCE_REVIEW.tsv").open("w", encoding="utf-8") as f:
        f.write("removed_package_id\tremaining_reference_file\n")
        for package, path in sorted(set(references)):
            f.write(f"{package}\t{path}\n")

    usage_after = shutil.disk_usage(mount)
    summary = {
        "status": "STAGED_OFFLINE_ONLY",
        "source_bin_sha256": data["source_bin_sha256"],
        "removed_package_count": len(package_records),
        "removed_apk_bytes": total_expected,
        "removed_directory_file_count": len(file_records),
        "removed_directory_file_bytes": sum(x["bytes"] for x in file_records),
        "remaining_system_apk_count": sum(len(v) for v in remaining.values()),
        "protected_core_verified": sorted(PROTECTED_CORE),
        "dynsystem": "present; not deleted; separate reversible ADB disable step supplied",
        "filesystem_free_bytes_before": usage_before.free,
        "filesystem_free_bytes_after": usage_after.free,
        "text_reference_count": len(set(references)),
        "note": "No super.bin rebuild, MStar container rebuild, signing, userdata change, or flashable UPDATE produced.",
    }
    (report / "TRIM_SUMMARY.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        raise
