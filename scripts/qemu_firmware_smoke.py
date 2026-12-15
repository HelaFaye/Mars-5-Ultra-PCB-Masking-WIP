#!/usr/bin/env python3
"""Boot the canonical non-actuating firmware in qemu_esp32 and check its safe-output contract.

Two steps:

  merge  Build one full-chip flash image from a PlatformIO build, using the flash images
         and offsets that ``pio project metadata --json-output`` reports. The chip size is
         the one the bootloader header declares (byte 3), as esptool merge-bin --pad-to-size.
  run    Boot that image on a qemu_esp32 board (https://github.com/HelaFaye/qemu_esp32,
         ``firmware/boards.py``), with the emulated GPIO logic analyzer recording GPIO1-10,
         then check the serial banner, the absence of panics/resets and the pad levels.

What this proves (SIMULATED evidence only): the compiled image boots on the qemu_esp32
ESP32-S3 model, prints the non-actuating banner, does not reset in the observed window,
never drives STEP/DIR/vacuum high and leaves the driver-enable pin high. The emulator's
pad levels are logical: a floating pin reads 0 and no external pull-up/down, driver
breakout, supply or USB VBUS behaviour is modelled. Virtual time is not wall-clock time
unless QEMU runs with -icount. It does not qualify the board, wiring or any actuator.

The script never contacts a printer, flashes hardware or enables actuators.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

MB = 1 << 20
DEFAULT_APP_OFFSET = 0x10000
QEMU_FLASH_SIZES = (2 * MB, 4 * MB, 8 * MB, 16 * MB)   # Espressif QEMU's esp32s3 flash models

# Canonical pin map (firmware/platformio/src/main.cpp, namespace pins). The test suite
# checks these against the firmware source so the emulator check cannot drift silently.
PIN_STEP = 1
PIN_DIR = 2
PIN_VACUUM = 8
PIN_ENABLE = 10
LA_PINS_MASK = 0x7FE                                      # GPIO1..GPIO10

BANNER_DONE = "[INFO] Firmware compilation does not qualify the board pinout or external wiring."
REQUIRED_LINES = (
    "Mars 5 Ultra PCB station controller",
    "[SAFE] Network services are not compiled into this baseline.",
    "[SAFE] Actuator enable is hard-disabled; no pump, vacuum, or servo command is accepted.",
    BANNER_DONE,
)
CRASH_PATTERNS = (
    r"Guru Meditation",
    r"assert failed",
    r"abort\(\) was called",
    r"Backtrace:",
    r"Detected size\(\d+k\) smaller than the size in the binary image header",
    r"Brownout detector was triggered",
)


# ---------------------------------------------------------------------------------------
# Image handling

def image_flash_size(data: bytes) -> int | None:
    """Flash size declared by an ESP32-S3 bootloader header at offset 0, or None."""
    if len(data) < 4 or data[0] != 0xE9:
        return None
    code = data[3] >> 4
    return MB << code if code <= 7 else None


def merge_images(images: list[tuple[int, bytes]], flash_size: int | None = None) -> bytes:
    """Place (offset, data) images in an erased (0xFF) chip-sized buffer."""
    if not images:
        raise ValueError("no flash images to merge")
    ordered = sorted(images)
    bootloader = dict(ordered).get(0)
    if flash_size is None:
        flash_size = image_flash_size(bootloader) if bootloader else None
        if flash_size is None:
            raise ValueError("no ESP bootloader header at offset 0; pass --flash-size")
    if flash_size not in QEMU_FLASH_SIZES:
        raise ValueError(f"flash size {flash_size} is not one QEMU's esp32s3 accepts (2/4/8/16 MB)")
    end = 0
    for offset, data in ordered:
        if offset < end:
            raise ValueError(f"flash image at 0x{offset:x} overlaps the previous image")
        end = offset + len(data)
        if end > flash_size:
            raise ValueError(f"flash image at 0x{offset:x} ends past the {flash_size // MB} MB chip")
    buffer = bytearray(b"\xff" * flash_size)
    for offset, data in ordered:
        buffer[offset:offset + len(data)] = data
    return bytes(buffer)


def images_from_metadata(metadata: dict, env: str) -> list[tuple[int, Path]]:
    """Flash images for one environment of ``pio project metadata --json-output``."""
    try:
        entry = metadata[env]
    except KeyError as exc:
        raise ValueError(f"environment {env!r} not in PlatformIO metadata") from exc
    extra = entry.get("extra") or {}
    images = [(int(item["offset"], 0), Path(item["path"])) for item in extra.get("flash_images", [])]
    prog = Path(entry["prog_path"])
    app = prog.with_suffix(".bin")
    app_offset = extra.get("application_offset", DEFAULT_APP_OFFSET)
    if isinstance(app_offset, str):
        app_offset = int(app_offset, 0)
    images.append((app_offset, app))
    return images


# ---------------------------------------------------------------------------------------
# Evidence evaluation (pure; unit-tested without QEMU)

def parse_vcd(text: str) -> dict[str, dict]:
    """Per-wire initial level and timed transitions from the qemu_esp32 logic-analyzer VCD."""
    names: dict[str, str] = {}
    wires: dict[str, dict] = {}
    now = 0
    in_dumpvars = False
    for raw in text.splitlines():
        line = raw.strip()
        match = re.match(r"\$var wire 1 (\S+) (\S+) \$end", line)
        if match:
            names[match.group(1)] = match.group(2)
            wires[match.group(2)] = {"initial": None, "edges": []}
            continue
        if line == "$dumpvars":
            in_dumpvars = True
            continue
        if line == "$end" and in_dumpvars:
            in_dumpvars = False
            continue
        if line.startswith("#"):
            now = int(line[1:])
            continue
        match = re.match(r"^([01xz])(\S+)$", line)
        if match and match.group(2) in names:
            wire = wires[names[match.group(2)]]
            level = match.group(1)
            if in_dumpvars:
                wire["initial"] = level
            else:
                wire["edges"].append((now, level))
    return wires


def final_level(wire: dict) -> str | None:
    return wire["edges"][-1][1] if wire["edges"] else wire["initial"]


def ever_high(wire: dict) -> bool:
    return wire["initial"] == "1" or any(level == "1" for _, level in wire["edges"])


def evaluate(log: str, wires: dict[str, dict], alive: bool, en_pullup: bool = False) -> dict:
    """Check the run against the canonical firmware's non-actuating contract.

    en_pullup: the run modelled the board pull-up on driver EN (GPIO10). EN must then be
    high from the first recorded instant (power-on) and never low. Without it, EN only
    has to be driven high by the firmware and stay high.
    """
    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "pass": bool(ok), "detail": detail})

    for line in REQUIRED_LINES:
        check(f"serial: {line}", line in log, "present" if line in log else "missing")
    crashes = [p for p in CRASH_PATTERNS if re.search(p, log)]
    check("no panic/assert/flash-size abort", not crashes, ", ".join(crashes) or "none")
    resets = log.count("rst:0x")
    check("single power-on boot (no reset)", resets <= 2 and alive,
          f"ROM reset banners={resets} (UART0+USB copies), QEMU alive={alive}")

    def wire(pin: int) -> dict | None:
        return wires.get(f"GPIO{pin}")

    for pin, role in ((PIN_STEP, "STEP"), (PIN_DIR, "DIR"), (PIN_VACUUM, "vacuum")):
        w = wire(pin)
        check(f"GPIO{pin} ({role}) never driven high", w is not None and not ever_high(w),
              "not recorded" if w is None else f"initial={w['initial']} edges={len(w['edges'])}")
    w = wire(PIN_ENABLE)
    if w is None:
        check(f"GPIO{PIN_ENABLE} (driver EN, active-low) held high", False, "not recorded")
    else:
        rises = [t for t, level in w["edges"] if level == "1"]
        falls_after_high = [t for t, level in w["edges"] if level == "0" and rises and t > rises[0]]
        check(f"GPIO{PIN_ENABLE} (driver EN, active-low) held high",
              final_level(w) == "1" and not falls_after_high,
              f"first driven high at {rises[0] if rises else None} ns virtual; "
              f"falls after high={len(falls_after_high)}")
        if en_pullup:
            # The analyzer opens when the GPIO block is realized, a moment before the
            # board pull-up's pin-link applies; both happen at 0 ns, before any CPU
            # instruction. The power-on level is the level after every t=0 event.
            at_power_on = w["initial"]
            for t, level in w["edges"]:
                if t <= 0:
                    at_power_on = level
            lows = [t for t, level in w["edges"] if t > 0 and level != "1"]
            check(f"GPIO{PIN_ENABLE} (driver EN) high from power-on with the board pull-up",
                  at_power_on == "1" and not lows,
                  f"level at 0 ns={at_power_on}; low/unknown edges after 0 ns={len(lows)}"
                  + (f" (first at {lows[0]} ns)" if lows else ""))
    return {
        "pass": all(item["pass"] for item in checks),
        "checks": checks,
        "en_pullup_modelled": en_pullup,
        "en_first_high_ns": next((t for t, level in (w or {"edges": []})["edges"] if level == "1"), None),
        "evidence_level": "SIMULATED (qemu_esp32 ESP32-S3 model; logical pad levels, no electrical model)",
    }


# ---------------------------------------------------------------------------------------
# Commands

def cmd_merge(args: argparse.Namespace) -> int:
    metadata = json.loads(Path(args.metadata).read_text(encoding="utf-8"))
    images = [(offset, path.read_bytes()) for offset, path in images_from_metadata(metadata, args.env)]
    flash_size = int(args.flash_size.rstrip("MBmb")) * MB if args.flash_size else None
    merged = merge_images(images, flash_size)
    Path(args.output).write_bytes(merged)
    print(f"merged {len(images)} images into {args.output} ({len(merged) // MB} MB)")
    for offset, data in sorted(images):
        print(f"  0x{offset:06x}  {len(data)} bytes")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    sys.path.insert(0, str(Path(args.qemu_esp32) / "firmware"))
    from boards import boot  # qemu_esp32's harness

    workdir = Path(args.workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)
    vcd = workdir / "gpio.vcd"
    extra = [
        "-global", f"driver=esp32s3.gpio,property=la-file,value={vcd}",
        "-global", f"driver=esp32s3.gpio,property=la-pins,value={LA_PINS_MASK:#x}",
    ]
    if args.en_pull == "up":
        # The specified board resistor from driver EN to 3.3 V (docs/BOM_and_Wiring.md):
        # qemu_esp32's pin-link with no device is a pull on the board. Logical only.
        extra += ["-device", f"esp32s3.pin-link,pin={PIN_ENABLE},pull=up"]
    node = boot(args.board, str(Path(args.flash).resolve()), str(workdir), name="mars5",
                no_reboot=True, extra=extra)
    try:
        banner = node.wait_for(re.escape(BANNER_DONE), args.boot_timeout)
        if banner:
            time.sleep(args.run_seconds)          # loop() keeps running; watch for resets
        alive = node.proc.poll() is None
    finally:
        # SIGTERM, not SIGKILL: QEMU's exit notifier flushes the logic-analyzer VCD.
        if node.proc.poll() is None:
            node.proc.terminate()
            try:
                node.proc.wait(10)
            except Exception:                     # noqa: BLE001 - fall back to the harness
                pass
        node.stop()
    log = node.log()
    wires = parse_vcd(vcd.read_text()) if vcd.exists() else {}
    report = evaluate(log, wires, alive, en_pullup=args.en_pull == "up")
    report.update({"board": args.board, "flash": str(args.flash), "qemu_esp32": str(args.qemu_esp32)})
    (workdir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    for item in report["checks"]:
        print(("PASS " if item["pass"] else "FAIL ") + item["check"] + " - " + item["detail"])
    print("RESULT:", "PASS" if report["pass"] else "FAIL", "-", report["evidence_level"])
    if not report["pass"]:
        print("---- serial log ----")
        print(log[-4000:])
    return 0 if report["pass"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    merge = sub.add_parser("merge", help="merge a PlatformIO build into one full-chip image")
    merge.add_argument("--metadata", required=True, help="output of pio project metadata --json-output")
    merge.add_argument("--env", default="esp32s3_supermini")
    merge.add_argument("--flash-size", help="override, e.g. 8MB (default: bootloader header)")
    merge.add_argument("-o", "--output", required=True)
    run = sub.add_parser("run", help="boot a merged image in qemu_esp32 and check it")
    run.add_argument("--qemu-esp32", required=True, help="qemu_esp32 checkout (for firmware/boards.py)")
    run.add_argument("--flash", required=True, help="merged full-chip image")
    run.add_argument("--board", default="esp32s3-supermini",
                     help="qemu_esp32 board (default: the 4 MB ESP32-S3FH4R2 SuperMini model, "
                          "matching the firmware's flash profile)")
    run.add_argument("--en-pull", choices=("up", "none"), default="up",
                     help="model the board pull-up on driver EN (GPIO10), as specified in "
                          "docs/BOM_and_Wiring.md (default), or none for firmware-only drive")
    run.add_argument("--workdir", required=True)
    run.add_argument("--boot-timeout", type=float, default=60.0)
    run.add_argument("--run-seconds", type=float, default=3.0)
    args = parser.parse_args(argv)
    if "QEMU_XTENSA" not in os.environ and args.command == "run":
        print("[INFO] QEMU_XTENSA is not set; qemu_esp32 will use qemu-system-xtensa from PATH")
    return cmd_merge(args) if args.command == "merge" else cmd_run(args)


if __name__ == "__main__":
    sys.exit(main())
