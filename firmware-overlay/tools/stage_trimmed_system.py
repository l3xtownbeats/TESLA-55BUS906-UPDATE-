#!/usr/bin/env python3
"""Fail-closed, read-only APK dependency audit for Tesla S906.

This tool never mutates the mounted filesystem, deletes APKs, rebuilds
super/MStar, signs, flashes, or touches userdata. Static scan results are
diagnostic only and do not replace device-level functional testing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import struct
import sys
import zipfile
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
# Read-only review scope for package dependency inspection. Entries are NOT deletion approvals.
# This utility never mutates the mounted filesystem or creates a modified system image.

DEX_ENTRY_RE = re.compile(r"(?:.*/)?classes(?:[2-9]|[1-9][0-9]+)?\.dex")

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
    """Resolve a path inside an Android image, rebasing absolute image symlinks.

    Android partition images commonly contain links such as /product -> /system/product.
    Host Path.resolve() follows those links against the runner's real root and falsely
    reports an escape. Resolve components inside the mounted image instead.
    """
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise RuntimeError(f"Unsafe manifest path: {relative}")
    root_abs = root.absolute()
    pending = list(rel.parts)
    resolved = []
    symlink_hops = 0
    while pending:
        component = pending.pop(0)
        if component in ("", "."):
            continue
        if component == "..":
            if not resolved:
                raise RuntimeError(f"Path escapes filesystem root: {relative}")
            resolved.pop()
            continue
        candidate = root_abs.joinpath(*resolved, component)
        if candidate.is_symlink():
            symlink_hops += 1
            if symlink_hops > 40:
                raise RuntimeError(f"Symlink loop while resolving image path: {relative}")
            link_target = Path(os.readlink(candidate))
            if link_target.is_absolute():
                resolved = []
                pending = list(link_target.parts[1:]) + pending
            else:
                pending = list(link_target.parts) + pending
            continue
        resolved.append(component)
    target = root_abs.joinpath(*resolved)
    if not target.is_relative_to(root_abs):
        raise RuntimeError(f"Path escapes filesystem root: {relative}")
    return target

def resolve_manifest_apk_path(mount: Path, system_root: Path, relative: str) -> Path:
    """Resolve historical inventory paths against either partition-root layout.

    The source inventory records paths relative to a mounted /system tree
    (for example system/app/Foo/Foo.apk). Android system-as-root images may
    expose the same file at the root of system.img (app/Foo/Foo.apk).
    Accept exactly one existing, contained candidate; fail closed otherwise.
    """
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise RuntimeError(f"Unsafe manifest path: {relative}")
    candidates = [safe_join(system_root, relative)]
    if rel.parts and rel.parts[0] == "system":
        candidates.append(safe_join(system_root, str(Path(*rel.parts[1:]))))
    # Different inventory layouts can converge on the same target through
    # Android absolute symlinks (e.g. product -> /system/product).
    candidates = list(dict.fromkeys(candidates))
    existing = [candidate for candidate in candidates if candidate.is_file()]
    if len(existing) != 1:
        checked = ", ".join(str(candidate) for candidate in candidates)
        if not existing:
            raise RuntimeError(
                f"Target APK missing in supported system partition layouts: {relative}; checked: {checked}"
            )
        raise RuntimeError(
            f"Ambiguous manifest APK path in multiple system partition layouts: {relative}; found: {existing}"
        )
    return existing[0]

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

def contains_any_in_archive(path: Path, needles: list[bytes]) -> list[bytes]:
    """Search compressed ZIP members (APK/JAR) for dotted IDs and DEX slash descriptors."""
    found = set()
    with zipfile.ZipFile(path) as archive:
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            if entry.file_size > 256 * 1024 * 1024:
                raise RuntimeError(
                    f"Archive member exceeds scan safety limit: {entry.filename} ({entry.file_size} bytes)"
                )
            try:
                data = archive.read(entry)
            except Exception as exc:
                raise RuntimeError(
                    f"Cannot inspect archive member {entry.filename} in {path}: {exc}"
                ) from exc
            for needle in needles:
                slash_form = needle.replace(b".", b"/")
                if needle in data or slash_form in data:
                    found.add(needle)
            if len(found) == len(needles):
                break
    return sorted(found)

def scan_package_file(path: Path, needles: list[bytes]) -> list[bytes]:
    """Fail closed for malformed ZIP-based APK/JAR files; scan archive members."""
    if path.suffix.lower() in {".apk", ".jar", ".zip"}:
        if not zipfile.is_zipfile(path):
            raise RuntimeError(f"Expected a readable ZIP/APK/JAR archive: {path}")
        return contains_any_in_archive(path, needles)
    return contains_any(path, needles)

def read_uleb128(data: bytes, offset: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while True:
        if offset >= len(data) or shift > 35:
            raise RuntimeError("Invalid DEX ULEB128")
        byte = data[offset]
        offset += 1
        value |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return value, offset
        shift += 7

def dex_strings(data: bytes) -> list[str]:
    if len(data) < 0x70 or not data.startswith(b"dex\n"):
        return []
    size, offset = struct.unpack_from("<II", data, 0x38)
    if size > 1_000_000 or offset + size * 4 > len(data):
        raise RuntimeError("Invalid DEX string table")
    output = []
    for index in range(size):
        string_off = struct.unpack_from("<I", data, offset + index * 4)[0]
        _, cursor = read_uleb128(data, string_off)
        end = data.find(b"\0", cursor)
        if end < 0:
            raise RuntimeError("Unterminated DEX string")
        output.append(data[cursor:end].decode("utf-8", errors="replace"))
    return output

def dex_package_string_methods(data: bytes, needles: list[bytes]) -> list[tuple[str, str, str]]:
    """Return methods whose DEX const-string instruction loads a candidate Package ID."""
    strings = dex_strings(data)
    if not strings:
        return []
    target_ids = {
        index: value for index, value in enumerate(strings)
        if any(needle.decode("ascii") in value for needle in needles)
    }
    if not target_ids:
        return []

    type_count, type_off = struct.unpack_from("<II", data, 0x40)
    method_count, method_off = struct.unpack_from("<II", data, 0x58)
    class_count, class_off = struct.unpack_from("<II", data, 0x60)
    if (type_count > 1_000_000 or method_count > 2_000_000 or
            class_count > 1_000_000 or type_off + type_count * 4 > len(data) or
            method_off + method_count * 8 > len(data) or
            class_off + class_count * 32 > len(data)):
        raise RuntimeError("Invalid DEX type/method/class table")

    type_strings = [
        strings[struct.unpack_from("<I", data, type_off + i * 4)[0]]
        for i in range(type_count)
    ]
    method_ids = [
        struct.unpack_from("<HHI", data, method_off + i * 8)
        for i in range(method_count)
    ]

    # Standard Dalvik instruction widths in 16-bit code units.
    widths = [1] * 256
    for op in (0x02, 0x05, 0x08, 0x13, 0x15, 0x16, 0x17, 0x19, 0x1A, 0x1C,
               0x1F, 0x20, 0x22, 0x23, 0x29, 0x2D, 0x2E, 0x2F, 0x30, 0x31,
               0x32, 0x33, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x3B,
               0x3C, 0x3D, 0x90, 0x91, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97,
               0x98, 0x99, 0x9A, 0x9B, 0x9C, 0x9D, 0x9E, 0x9F, 0xA0, 0xA1,
               0xA2, 0xA3, 0xA4, 0xA5, 0xA6, 0xA7, 0xA8, 0xA9, 0xAA, 0xAB,
               0xAC, 0xAD, 0xAE, 0xAF, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5,
               0xD6, 0xD7, 0xD8, 0xD9, 0xDA, 0xDB, 0xDC, 0xDD, 0xDE, 0xDF,
               0xE0, 0xE1, 0xE2, 0xFE, 0xFF):
        widths[op] = 2
    for op in range(0x44, 0x6E):
        widths[op] = 2
    for op in range(0x6E, 0x73):
        widths[op] = 3
    for op in range(0x74, 0x79):
        widths[op] = 3
    for op in (0x14, 0x1B, 0x24, 0x25, 0x26, 0x2A, 0x2B, 0x2C, 0xFC, 0xFD):
        widths[op] = 3
    widths[0x18] = 5
    widths[0xFA] = 4
    widths[0xFB] = 4

    def scan_code(code_off: int, owner: str, method_name: str) -> list[tuple[str, str, str]]:
        if code_off + 16 > len(data):
            return []
        insns_size = struct.unpack_from("<I", data, code_off + 12)[0]
        insns_off = code_off + 16
        if insns_size > 10_000_000 or insns_off + insns_size * 2 > len(data):
            return []
        units = struct.unpack_from("<" + "H" * insns_size, data, insns_off)
        hits = []
        pc = 0
        while pc < insns_size:
            unit = units[pc]
            opcode = unit & 0xFF
            if opcode == 0x00 and unit in (0x0100, 0x0200, 0x0300):
                if pc + 1 >= insns_size:
                    break
                if unit == 0x0100:
                    count = units[pc + 1]
                    width = 4 + count * 2
                elif unit == 0x0200:
                    count = units[pc + 1]
                    width = 2 + count * 4
                else:
                    if pc + 3 >= insns_size:
                        break
                    element_width = units[pc + 1]
                    count = units[pc + 2] | (units[pc + 3] << 16)
                    width = 4 + (element_width * count + 1) // 2
                pc += max(1, width)
                continue
            string_index = None
            if opcode == 0x1A and pc + 1 < insns_size:
                string_index = units[pc + 1]
            elif opcode == 0x1B and pc + 2 < insns_size:
                string_index = units[pc + 1] | (units[pc + 2] << 16)
            if string_index in target_ids:
                hits.append((owner, method_name, target_ids[string_index]))
            pc += max(1, widths[opcode])
        return hits

    hits = []
    for class_index in range(class_count):
        record = struct.unpack_from("<IIIIIIII", data, class_off + class_index * 32)
        class_idx, _, _, _, _, _, class_data_off, _ = record
        if class_idx >= len(type_strings) or not class_data_off:
            continue
        owner = type_strings[class_idx]
        cursor = class_data_off
        static_count, cursor = read_uleb128(data, cursor)
        instance_count, cursor = read_uleb128(data, cursor)
        direct_count, cursor = read_uleb128(data, cursor)
        virtual_count, cursor = read_uleb128(data, cursor)
        for _ in range(static_count + instance_count):
            _, cursor = read_uleb128(data, cursor)
            _, cursor = read_uleb128(data, cursor)
        for method_group_count in (direct_count, virtual_count):
            method_index = 0
            for _ in range(method_group_count):
                delta, cursor = read_uleb128(data, cursor)
                method_index += delta
                _, cursor = read_uleb128(data, cursor)  # access flags
                code_off, cursor = read_uleb128(data, cursor)
                if method_index >= len(method_ids) or not code_off:
                    continue
                method_class, _, name_index = method_ids[method_index]
                if method_class != class_idx or name_index >= len(strings):
                    continue
                hits.extend(scan_code(code_off, owner, strings[name_index]))
    return hits

def reference_details(path: Path, packages: list[str], mount: Path) -> list[str]:
    needles = [package.encode("ascii") for package in packages]
    rows = [f"FILE {path.relative_to(mount)} bytes={path.stat().st_size} sha256={sha256(path)}"]
    try:
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as archive:
                for entry in archive.namelist():
                    try:
                        data = archive.read(entry)
                        if DEX_ENTRY_RE.fullmatch(entry):
                            for needle in needles:
                                if needle in data or needle.replace(b".", b"/") in data:
                                    rows.append(f"  DEX_STRING_OR_TYPE package={needle.decode('ascii')} member={entry}")
                            for owner, method, value in dex_package_string_methods(data, needles):
                                rows.append(f"  DEX {entry}: {owner}->{method} const-string {value}")
                        else:
                            # Inspect every non-DEX ZIP member too. Whole-file byte
                            # hits alone did not reveal which compressed member matched.
                            for needle in needles:
                                start = 0
                                while True:
                                    offset = data.find(needle, start)
                                    if offset < 0:
                                        break
                                    left = max(0, offset - 80)
                                    right = min(len(data), offset + len(needle) + 80)
                                    excerpt = re.sub(rb"[^ -~]", b".", data[left:right]).decode("ascii", errors="replace")
                                    rows.append(
                                        f"  ZIP_RAW {entry} offset=0x{offset:x} "
                                        f"package={needle.decode('ascii')} context={excerpt}"
                                    )
                                    start = offset + len(needle)
                    except Exception as exc:
                        rows.append(f"  ZIP_MEMBER {entry}: analysis_error={exc}")
        else:
            data = path.read_bytes()
            for package in packages:
                needle = package.encode("ascii")
                start = 0
                while True:
                    offset = data.find(needle, start)
                    if offset < 0:
                        break
                    left = max(0, offset - 80)
                    right = min(len(data), offset + len(needle) + 80)
                    excerpt = re.sub(rb"[^ -~]", b".", data[left:right]).decode("ascii", errors="replace")
                    rows.append(f"  RAW offset=0x{offset:x} package={package} context={excerpt}")
                    start = offset + len(needle)
    except Exception as exc:
        rows.append(f"  ANALYSIS_ERROR {exc}")
    if len(rows) == 1:
        rows.append("  No matching DEX const-string or raw byte occurrence extracted")
    return rows

def format_reference_report(lines: list[str]) -> str:
    """Join report lines using real newline separators."""
    return "\n".join(lines)

def write_reference_details(system_root: Path, mount: Path, report: Path,
                            reference_rows: list[tuple[str, str]]) -> None:
    grouped = {}
    for package, relative_path in sorted(set(reference_rows)):
        grouped.setdefault(relative_path, set()).add(package)
    lines = [
        "Static package-reference details.",
        "DEX const-string entries identify methods that embed a package ID; they are not by themselves proof of runtime execution.",
        "Review every match before removing its target package.",
        ""
    ]
    for relative_path, packages in sorted(grouped.items()):
        source = safe_join(mount, relative_path)
        lines.extend(reference_details(source, sorted(packages), mount))
        lines.append("")
    (report / "TRIM_REFERENCE_DETAILS.txt").write_text(
        format_reference_report(lines) + "\n", encoding="utf-8"
    )

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mount", required=True, type=Path,
                        help="Root of mounted system.img")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--review-scope", required=True, type=Path,
                        help="Package IDs selected for read-only dependency review; not a deletion allowlist")
    parser.add_argument("--report-dir", required=True, type=Path)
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
        line.strip() for line in args.review_scope.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    if not allowed:
        raise RuntimeError("Review-scope list is empty")
    unknown = sorted(allowed - set(candidates))
    protected = sorted(allowed & PROTECTED_PACKAGES)
    if unknown:
        raise RuntimeError(f"Review scope contains packages not in measured audit: {unknown}")
    if protected:
        raise RuntimeError(f"Review scope unexpectedly includes protected feature packages: {protected}")

    targets = []
    for package in sorted(allowed):
        record = candidates[package]
        apk = resolve_manifest_apk_path(mount, system_root, record["path"])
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
    scan_roots = [system_root]
    vendor_root = mount / "vendor"
    if vendor_root.is_dir():
        scan_roots.append(vendor_root)
    for scan_root in scan_roots:
        for path in scan_root.rglob("*"):
            if not path.is_file() or path.is_symlink():
                continue
            if any(path.resolve() == d or d in path.resolve().parents for d in target_dirs):
                continue
            try:
                if path.stat().st_size > 512 * 1024 * 1024:
                    continue
                hits = scan_package_file(path, needles)
            except (OSError, zipfile.BadZipFile) as exc:
                raise RuntimeError(f"Unable to scan reference source {path}: {exc}") from exc
            for hit in hits:
                ref_rows.append((hit.decode("utf-8"), str(path.relative_to(mount))))

    with (report / "TRIM_REFERENCE_SCAN.tsv").open("w", encoding="utf-8") as stream:
        stream.write("candidate_package_id\treferencing_file\n")
        for package, path in sorted(set(ref_rows)):
            stream.write(f"{package}\t{path}\n")
    write_reference_details(system_root, mount, report, ref_rows)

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
            print(f"BLOCKING_REFERENCE\t{package}\t{referencing_file}", file=sys.stderr)
        print("BLOCKING_DIRECT_REFERENCES_END", file=sys.stderr)
    summary = {
        "mode": "READ_ONLY_AUDIT_ONLY",
        "source_bin_sha256_expected": EXPECTED_SOURCE_SHA256,
        "review_scope_packages": sorted(allowed),
        "review_scope_apk_bytes": sum(x[3] for x in targets),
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

    # Read-only audit: static references are recorded, but no package is deleted.
    # A clean scan is not proof of missing runtime dependencies and does not replace TV testing.
    summary["mode"] = "READ_ONLY_AUDIT_ONLY"
    summary["status"] = "BLOCKED_REFERENCES_FOUND" if blocked else "AUDIT_COMPLETE_NO_FILES_CHANGED"
    summary["removed_package_count"] = 0
    summary["filesystem_changes"] = False
    summary["functional_tests_passed"] = False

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
