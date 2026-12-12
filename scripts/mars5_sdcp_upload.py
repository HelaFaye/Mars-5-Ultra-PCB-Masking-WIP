#!/usr/bin/env python3
"""Local-only .goo preflight; live Mars 5 Ultra SDCP operations are disabled.

The command name is retained for compatibility with the original handoff. This
implementation does not import networking libraries or contact a printer.
"""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path

NETWORK_OPERATIONS_ENABLED = False

def file_md5(path: Path) -> str:
    """Return the MD5 used by legacy transfer notes, for metadata only."""
    digest = hashlib.md5()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()

def _live_operation_disabled(operation: str) -> None:
    raise RuntimeError(
        f"{operation} is disabled: Mars 5 Ultra model/firmware protocol and "
        "physical safety interlocks have not been qualified"
    )

def discover_printer(*_args, **_kwargs):
    _live_operation_disabled("SDCP discovery")

def upload_goo_http(*_args, **_kwargs):
    _live_operation_disabled("SDCP upload")

def start_print_ws(*_args, **_kwargs):
    _live_operation_disabled("SDCP print start")

def watch_sdcp_sync(*_args, **_kwargs):
    _live_operation_disabled("SDCP telemetry synchronization")

def run_dual_side_flip_cycle(*_args, **_kwargs):
    _live_operation_disabled("Dual-sided automation")

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect a Mars 5 Ultra .goo file locally; network actions are disabled"
    )
    parser.add_argument("goo_file", type=Path, help="Path to a candidate .goo file")
    parser.add_argument("--upload", action="store_true", help="Disabled: no printer upload")
    parser.add_argument("--start", action="store_true", help="Disabled: no print start")
    parser.add_argument("--watch", action="store_true", help="Disabled: no live telemetry")
    parser.add_argument("--side2", type=Path, help="Disabled: no dual-sided sequence")
    parser.add_argument("--yes", action="store_true", help="Disabled: no confirmation bypass")
    args = parser.parse_args()
    if args.upload or args.start or args.watch or args.side2 is not None or args.yes:
        parser.error(
            "Live SDCP discovery/upload/start, telemetry-triggered actuation, and "
            "dual-side control are disabled pending exact Mars 5 Ultra protocol "
            "verification and physical safety qualification."
        )
    goo_path = args.goo_file.expanduser().resolve()
    if not goo_path.is_file():
        parser.error(f"File not found: {goo_path}")
    print("SAFE LOCAL DRY RUN — no network socket opened and no printer/ESP32 command sent")
    print(f"File: {goo_path}")
    print(f"Bytes: {goo_path.stat().st_size}")
    print(f"MD5: {file_md5(goo_path)}")
    print("This checks file metadata only; it does not validate the .goo format or printer compatibility.")

if __name__ == "__main__":
    main()
