#!/usr/bin/env python3
"""Validate the TESLA S906 dual install-mode safety contract (no device writes)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

POLICY = Path(__file__).resolve().parents[1] / "install-mode-policy.json"
EXPECTED_MODES = {"update_preserve_data", "clean_install"}
FORBIDDEN = (
    "mmc rmgpt",
    "mmc create userdata",
    "mmc erase.p userdata",
    "bypass Secure Boot",
    "bypass AVB",
)
REQUIRED_PRESERVE = {
    "GPT / partition table", "MBOOT", "MBOOTBAK", "OP-TEE", "boot",
    "recovery", "DTBO", "vbmeta", "vbmeta_system", "tvcertificate",
    "tvconfig", "factory", "NVRAM", "PQ/AQ", "EDID", "TCON",
    "panel gamma and timing", "MAC address and serial number",
    "panel and audio calibration",
}


def main() -> int:
    data = json.loads(POLICY.read_text(encoding="utf-8"))
    assert data.get("schema_version") == 1
    assert data.get("policy_status") == "DESIGN_ONLY_NOT_FLASHABLE"
    assert data.get("default_mode") == "update_preserve_data"
    installer = data["installer"]
    assert installer["exists"] is False
    assert installer["release_enabled"] is False
    assert installer["oem_signing_path_verified"] is False
    assert installer["update_verifier_acceptance_verified"] is False
    assert installer["recovery_on_identical_spare_board_verified"] is False

    modes = data["modes"]
    assert set(modes) == EXPECTED_MODES
    update = modes["update_preserve_data"]
    assert update["default"] is True
    assert update["release_enabled"] is False
    assert update["preserve_userdata"] is True
    assert update["erase_targets"] == []
    assert "userdata" not in update["write_targets"]

    clean = modes["clean_install"]
    assert clean["default"] is False
    assert clean["release_enabled"] is False
    assert clean["preserve_userdata"] is False
    assert clean["erase_targets"] == ["userdata"]
    assert "userdata" not in clean["write_targets"]
    assert clean["require_explicit_user_selection"] is True

    preserve = set(data["always_preserve"])
    missing = REQUIRED_PRESERVE - preserve
    assert not missing, f"Missing protected targets: {sorted(missing)}"
    all_text = json.dumps(data, ensure_ascii=False).lower()
    for token in FORBIDDEN:
        assert token.lower() in all_text, f"Missing forbidden-operation guard: {token}"
    assert all(v is False for v in data["release_gates"].values())

    print("PASS: both install modes are defined.")
    print("PASS: update mode cannot erase userdata.")
    print("PASS: clean mode can erase userdata only.")
    print("PASS: GPT, boot/security, factory and panel calibration are protected.")
    print("PASS: installer/signing/recovery gates remain closed; no flashable output.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"INSTALL MODE POLICY ERROR: {exc}", file=sys.stderr)
        raise
