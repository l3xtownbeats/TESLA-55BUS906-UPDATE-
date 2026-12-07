#!/usr/bin/env python3
"""Fail-closed, offline-only APK trim staging for Tesla S906.

Default mode is AUDIT ONLY. --apply can remove ONLY package IDs in the
reviewed safe list. It never rebuilds super/MStar, signs, flashes, or touches
userdata. All feature-bearing and unverified packages stay in the image.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

EXPECTED_SOURCE_SHA256 = "7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd"
PROTECTED_PACKAGES = {
    # Android / Google base
    "com.android.tv.settings", "com.android.systemui",
    "com.google.android.permissioncontroller", "com.android.vending",
    "com.google.android.gms", "com.google.android.gsf",
    "com.google.android.inputmethod.latin",
    # TV, tuner, hardware and OEM services
    "com.smartdevice.livetv", "com.mediatek.tvinput",
    "com.mediatek.tvinputservice.arbitratorservice",
    "com.mediatek.tv.agent", "com.mediatek.network",
    "com.mediatek.hotkey.dispatcher", "com.smartdevice.factory",
    "com.smartdevice.firewall", "com.android.bluetooth",
    # Full-feature preservation holds
    "com.google.android.katniss", "com.smartdevice.duplebluetooth",
    "com.tianci.localmedia", "com.mstar.netflixobserver",
    "com.mediatek.partner.netflix", "com.google.android.backdrop",
    "com.google.android.sss.authbridge", "com.google.android.apps.mediashell",
    "com.google.android.tv.remote.service", "com.smartdevice.dtv.icast",
    "com.google.android.tts", "com.google.android.marvin.talkback",
    "com.android.companiondevicemanager", "com.smartdevice.myapp",
    "com.mstar.android.tv.disclaimercustomization",
    "com.android.providers.userdictionary", "com.android.localtransport",
    "com.android.sharedstoragebackup", "android.autoinstalls.config.SW",
    "com.android.dynsystem",
    # Stock home and setup rollback
    "com.google.android.tvlauncher", "com.google.android.tungsten.setupwraith",
    "com.google.android.leanbacklauncher.partnercustomizer",
    "com.smartdevice.leanbacklauncher.customizer",
    "com.mediatek.wwtv.setupwizard",
}
TEXT_SUFFIXES = {
    ".xml", ".rc", ".conf", ".cfg", ".prop", ".json", ".ini",
    ".kl", ".txt", ".sh", ".mk", ".bp",
}

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def pkg_from_aapt(apk: Path) -> str:
    result = subprocess.run(
        ["aapt", "dump", "badging", str(apk)],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    match = re.search(r"^package: name='([^']+)'", result.stdout, re.M)
    if not match:
        raise RuntimeError(f"Cannot read APK identity: {apk}")
    return match.group(1)

def safe_join(root: Path, relative: str) -> Path:
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise RuntimeError(f"Unsafe manifest path: {relative}")
    target = root / rel
    if not target.resolve().is_relative_to(root.resolve()):
        raise RuntimeError(f"Path escapes filesystem root: {relative}")
    return target

def contains_any(path: Path, needles: list[bytes]) -> list[bytes]:
    found = set()
    overlap = max((len(n) for n in needles), default=1) - 1
    tail = b""
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            block = tail + chunk
            for needle in needles:
                if needle not in found and needle in block:
                    found.add(needle)
            if len(found) == len(needles):
                break
            tail = block[-overlap:] if overlap > 0 else b""
    return sorted(found)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mount", required=True, type=Path,
                        help="Root of mounted system.img")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--safe-list", required=True, type=Path,
                        help="Reviewed package IDs allowed for staging removal")
    parser.add_argument("--report-dir", required=True, type=Path)
    parser.add_argument("--apply", action="store_true",
                        help="Actually remove only safe-list packages from this offline copy")
    args = parser.parse_args()

    mount = args.mount.resolve()
    system_root = mount / "system"
    report = args.report_dir.resolve()
    report.mkdir(parents=True, exist_ok=True)
    if not system_root.is_dir():
        raise RuntimeError(
            f"Expected system-as-root tree at {system_root}; refusing to guess filesystem layout"
        )

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    audit = manifest["measured_apk_size_audit"]
    candidates = {}
    for group_name in ("remove_after_dependency_audit", "remove_after_functional_tests"):
        for package, record in audit[group_name]["packages"].items():
            if package in candidates:
                raise RuntimeError(f"Duplicate candidate Package ID: {package}")
            candidates[package] = record

    allowed = {
        line.strip() for line in args.safe_list.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    if not allowed:
        raise RuntimeError("Safe removal list is empty")
    unknown = sorted(allowed - set(candidates))
    protected = sorted(allowed & PROTECTED_PACKAGES)
    if unknown:
        raise RuntimeError(f"Safe list contains packages not in measured audit: {unknown}")
    if protected:
        raise RuntimeError(f"Safe list attempts to remove protected feature packages: {protected}")

    targets = []
    for package in sorted(allowed):
        record = candidates[package]
        apk = safe_join(mount, record["path"])
        if not apk.is_file():
            raise RuntimeError(f"Target APK missing: {package} ({record['path']})")
        actual_package = pkg_from_aapt(apk)
        if actual_package != package:
            raise RuntimeError(f"Package mismatch at {apk}: expected {package}, got {actual_package}")
        actual_size = apk.stat().st_size
        if actual_size != int(record["size_bytes"]):
            raise RuntimeError(
                f"APK size changed for {package}: actual={actual_size}, expected={record['size_bytes']}"
            )
        actual_hash = sha256(apk)
        expected_hash = record.get("sha256")
        if expected_hash and actual_hash.lower() != str(expected_hash).lower():
            raise RuntimeError(
                f"APK SHA-256 changed for {package}: actual={actual_hash}, expected={expected_hash}"
            )
        if not expected_hash:
            raise RuntimeError(f"Missing pinned SHA-256 in manifest for approved package: {package}")
        targets.append((package, apk, apk.parent, actual_size, actual_hash))

    # A whole app directory is removed during staging. Prove that each target
    # directory contains APKs only for packages on the approved removal list;
    # otherwise deleting the directory could silently remove a second app.
    target_dirs = {directory.resolve() for _, _, directory, _, _ in targets}
    ordered_dirs = sorted(target_dirs, key=lambda p: len(p.parts))
    for index, directory in enumerate(ordered_dirs):
        for other in ordered_dirs[index + 1:]:
            if directory in other.parents:
                raise RuntimeError(
                    f"Overlapping removal directories; refusing recursive deletion: {directory} contains {other}"
                )
        if directory.is_symlink():
            raise RuntimeError(f"Refusing symlink target directory: {directory}")
        contained_apks = sorted(directory.rglob("*.apk"))
        if not contained_apks:
            raise RuntimeError(f"Target directory contains no APK files: {directory}")
        for contained_apk in contained_apks:
            contained_package = pkg_from_aapt(contained_apk)
            if contained_package not in allowed:
                raise RuntimeError(
                    f"Refusing to delete shared app directory {directory}: "
                    f"it also contains non-approved package {contained_package} ({contained_apk})"
                )

    # Verify the full protected set before any change.
    existing = {}
    for apk in system_root.rglob("*.apk"):
        try:
            existing.setdefault(pkg_from_aapt(apk), []).append(apk)
        except Exception:
            continue
    missing = sorted(PROTECTED_PACKAGES - set(existing))
    if missing:
        raise RuntimeError(f"Protected functions already missing in source image: {missing}")

    # Check references from remaining system text and binary files.
    # This catches direct package-name references, but cannot prove the absence
    # of dynamic/native dependencies; that still requires device testing.
    needles = [p.encode("utf-8") for p in sorted(allowed)]
    ref_rows = []
    target_dirs = {directory.resolve() for _, _, directory, _, _ in targets}
    for path in system_root.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        if any(path.resolve() == d or d in path.resolve().parents for d in target_dirs):
            continue
        try:
            if path.stat().st_size > 512 * 1024 * 1024:
                continue
            hits = contains_any(path, needles)
        except OSError:
            continue
        for hit in hits:
            ref_rows.append((hit.decode("utf-8"), str(path.relative_to(mount))))

    with (report / "TRIM_REFERENCE_SCAN.tsv").open("w", encoding="utf-8") as stream:
        stream.write("candidate_package_id\treferencing_file\n")
        for package, path in sorted(set(ref_rows)):
            stream.write(f"{package}\t{path}\n")

    # Record the full directory footprint and per-file hashes before changing anything.
    directory_rows = []
    file_rows = []
    for package, apk, directory, apk_size, apk_hash in targets:
        files = sorted(p for p in directory.rglob("*") if p.is_file() and not p.is_symlink())
        directory_rows.append({
            "package": package,
            "apk_path": str(apk.relative_to(mount)),
            "apk_bytes": apk_size,
            "apk_sha256": apk_hash,
            "directory": str(directory.relative_to(mount)),
            "directory_file_count": len(files),
            "directory_file_bytes": sum(p.stat().st_size for p in files),
        })
        for path in files:
            file_rows.append((package, str(path.relative_to(mount)),
                              path.stat().st_size, sha256(path)))

    with (report / "TRIM_FILES_SHA256.tsv").open("w", encoding="utf-8") as stream:
        stream.write("package\tpath\tbytes\tsha256\n")
        for package, path, size, digest in sorted(file_rows):
            stream.write(f"{package}\t{path}\t{size}\t{digest}\n")

    blocked = sorted({package for package, _ in ref_rows})
    if blocked:
        print("BLOCKING_DIRECT_REFERENCES_BEGIN", file=sys.stderr)
        for package, referencing_file in sorted(set(ref_rows)):
            print(f"BLOCKING_REFERENCE\\t{package}\\t{referencing_file}", file=sys.stderr)
        print("BLOCKING_DIRECT_REFERENCES_END", file=sys.stderr)
    summary = {
        "mode": "APPLY_TO_OFFLINE_COPY" if args.apply else "AUDIT_ONLY",
        "source_bin_sha256_expected": EXPECTED_SOURCE_SHA256,
        "safe_list_packages": sorted(allowed),
        "safe_list_apk_bytes": sum(x[3] for x in targets),
        "candidate_directories": directory_rows,
        "direct_package_references": len(set(ref_rows)),
        "reference_blocked_packages": blocked,
        "protected_package_count_verified": len(PROTECTED_PACKAGES),
        "protected_packages_verified": sorted(PROTECTED_PACKAGES),
        "dynamic_system_updates": "retained in system image; reversible ADB disable script is separate",
        "limitations": [
            "No static scan can prove absence of all JNI, reflection, binder, RPC, or dynamic-intent dependencies.",
            "No physical TV test was performed by this staging workflow.",
            "No super.bin/MStar BIN rebuild, AVB signing, update package, userdata operation, or flash occurred."
        ]
    }

    if args.apply:
        if blocked:
            raise RuntimeError(
                "Fail-closed: direct references found for these candidate packages; "
                f"nothing was deleted: {blocked}"
            )
        for package, apk, directory, _, _ in targets:
            shutil.rmtree(directory)
            print(f"STAGED_REMOVAL {package}: {directory.relative_to(mount)}")

        remaining = {}
        for apk in system_root.rglob("*.apk"):
            try:
                remaining.setdefault(pkg_from_aapt(apk), []).append(apk)
            except Exception:
                continue
        still_present = sorted(allowed & set(remaining))
        missing_after = sorted(PROTECTED_PACKAGES - set(remaining))
        if still_present or missing_after:
            raise RuntimeError(
                f"Post-trim verification failed: target_left={still_present}; protected_missing={missing_after}"
            )
        summary["removed_package_count"] = len(allowed)
        summary["removed_directory_file_count"] = len(file_rows)
        summary["removed_directory_file_bytes"] = sum(x[2] for x in file_rows)
        summary["status"] = "STAGED_OFFLINE_COPY_ONLY"
    else:
        summary["status"] = "NO_FILES_CHANGED_AUDIT_ONLY"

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
