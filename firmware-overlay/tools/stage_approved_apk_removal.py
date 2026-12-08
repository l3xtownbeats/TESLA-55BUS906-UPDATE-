#!/usr/bin/env python3
"""Stage explicitly approved APK removals in a COPY of the original system image.

The mounted source image is never modified. This script requires a successful
read-only system+vendor dependency scan and verifies package identity, pinned
hashes, protected APKs, and post-removal absence. It does not rebuild super.bin,
sign AVB/MStar payloads, flash, or alter userdata.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage_trimmed_system as audit


def load_approved(manifest_path: Path, scope_path: Path) -> tuple[dict, set[str]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    approved = {
        line.strip()
        for line in scope_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    if not approved:
        raise RuntimeError("Approved removal scope is empty")
    if not approved.issubset(set(manifest.get("owner_approved_remove", []))):
        raise RuntimeError("Scope file contains a package without owner approval")
    if approved != set(manifest.get("remove_after_dependency_audit", [])):
        raise RuntimeError("Scope file must exactly match the dependency-audit staging tier")
    if approved & set(manifest.get("review_hold_not_approved_for_removal", [])):
        raise RuntimeError("An approved package is still present in review_hold_not_approved_for_removal")
    return manifest, approved


def package_records(manifest: dict) -> dict:
    groups = manifest["measured_apk_size_audit"]
    records = {}
    for group in ("remove_after_dependency_audit", "remove_after_functional_tests"):
        records.update(groups[group]["packages"])
    return records


def verify_stage(stage_root: Path, manifest: dict, approved: set[str], report: Path) -> dict:
    found = {}
    for apk in stage_root.rglob("*.apk"):
        if apk.is_file() and not apk.is_symlink():
            package = audit.pkg_from_aapt(apk)
            found.setdefault(package, []).append(apk)
    remaining = sorted(approved & set(found))
    if remaining:
        raise RuntimeError(f"Approved packages remain after staging: {remaining}")
    missing_protected = sorted(audit.PROTECTED_PACKAGES - set(found))
    if missing_protected:
        raise RuntimeError(f"Protected packages missing after staging: {missing_protected}")
    result = {
        "mode": "STAGED_COPY_VERIFIED_NOT_FLASHABLE",
        "approved_packages": sorted(approved),
        "removed_package_count": len(approved),
        "packages_absent_after_stage": sorted(approved),
        "protected_package_count_verified": len(audit.PROTECTED_PACKAGES),
        "protected_packages_missing": [],
        "filesystem_changes": True,
        "original_source_image_modified": False,
        "functional_tests_passed": False,
        "flashable": False,
        "blockers": [
            "No OEM-approved AVB/MStar signing key or signed update path is available.",
            "No physical TV functional test has been performed with this modified system image."
        ]
    }
    report.mkdir(parents=True, exist_ok=True)
    (report / "APK_REMOVAL_STAGE_VERIFICATION.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage-root", type=Path, required=True,
                        help="Writable mount root of a copied system.img")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--approved-list", type=Path, required=True)
    parser.add_argument("--audit-summary", type=Path, required=True)
    parser.add_argument("--report-dir", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    manifest, approved = load_approved(args.manifest, args.approved_list)
    summary = json.loads(args.audit_summary.read_text(encoding="utf-8"))
    if summary.get("mode") != "READ_ONLY_AUDIT_ONLY":
        raise RuntimeError("Expected successful read-only dependency audit summary")
    if summary.get("source_bin_sha256_expected") != audit.EXPECTED_SOURCE_SHA256:
        raise RuntimeError("Dependency audit source BIN hash does not match pinned firmware")
    if summary.get("reference_blocked_packages"):
        raise RuntimeError(
            "Static direct references block removal: "
            + ", ".join(summary["reference_blocked_packages"])
        )
    if summary.get("direct_package_references") != 0:
        raise RuntimeError("Unexpected direct package references in dependency audit")
    if summary.get("filesystem_changes") is not False or summary.get("removed_package_count") != 0:
        raise RuntimeError("Dependency audit was not read-only")

    if args.verify_only:
        verification_path = args.report_dir / "APK_REMOVAL_STAGE_VERIFICATION.json"
        previous = json.loads(verification_path.read_text(encoding="utf-8")) if verification_path.is_file() else {}
        result = verify_stage(args.stage_root, manifest, approved, args.report_dir)
        for key in ("removed_directories", "removed_apk_inventory", "source_apk_bytes", "staged_directory_bytes"):
            if key in previous:
                result[key] = previous[key]
        verification_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    records = package_records(manifest)
    if not approved.issubset(records):
        raise RuntimeError(f"Approved packages missing pinned inventory records: {sorted(approved - set(records))}")

    staged_rows = []
    directories = set()
    for package in sorted(approved):
        record = records[package]
        apk = audit.resolve_manifest_apk_path(args.stage_root, args.stage_root, record["path"])
        actual_package = audit.pkg_from_aapt(apk)
        if actual_package != package:
            raise RuntimeError(f"Package mismatch at {apk}: expected {package}, got {actual_package}")
        if apk.stat().st_size != int(record["size_bytes"]):
            raise RuntimeError(f"APK size mismatch for {package}")
        expected_hash = record.get("sha256")
        if not expected_hash or audit.sha256(apk).lower() != str(expected_hash).lower():
            raise RuntimeError(f"APK SHA-256 mismatch for {package}")
        directory = apk.parent
        if directory.is_symlink() or not directory.is_dir():
            raise RuntimeError(f"Unsafe package directory: {directory}")
        contained_apks = sorted(directory.rglob("*.apk"))
        for other_apk in contained_apks:
            other_package = audit.pkg_from_aapt(other_apk)
            if other_package not in approved:
                raise RuntimeError(
                    f"Refusing to remove shared directory {directory}; contains {other_package}"
                )
        directories.add(directory)
        staged_rows.append({
            "package": package,
            "apk_path": str(apk.relative_to(args.stage_root)),
            "apk_bytes": apk.stat().st_size,
            "apk_sha256": audit.sha256(apk),
            "directory": str(directory.relative_to(args.stage_root)),
            "directory_file_count": sum(1 for p in directory.rglob("*") if p.is_file()),
            "directory_file_bytes": sum(p.stat().st_size for p in directory.rglob("*") if p.is_file()),
        })

    ordered = sorted(directories, key=lambda p: len(p.parts))
    for index, directory in enumerate(ordered):
        if any(directory in other.parents for other in ordered[index + 1:]):
            raise RuntimeError(f"Overlapping package directories: {directory}")

    for directory in ordered:
        shutil.rmtree(directory)

    # Re-check all APK identities and the full protected package set after deletion.
    result = verify_stage(args.stage_root, manifest, approved, args.report_dir)
    result["removed_directories"] = [str(p.relative_to(args.stage_root)) for p in ordered]
    result["removed_apk_inventory"] = staged_rows
    result["source_apk_bytes"] = sum(row["apk_bytes"] for row in staged_rows)
    result["staged_directory_bytes"] = sum(row["directory_file_bytes"] for row in staged_rows)
    (args.report_dir / "APK_REMOVAL_STAGE_VERIFICATION.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        raise
