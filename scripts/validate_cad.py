#!/usr/bin/env python3
"""Compile every documented OpenSCAD export mode and reject empty/invalid STL."""
from __future__ import annotations
import argparse
import math
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = {
    "mars5_ultra_pcb_jig.scad": (0, 1, 2),
    "mars5_direct_carriage_platen.scad": (1,),
    "mars5_carriage_flipper.scad": (1, 2, 3),
    "mars5_side_station_enclosure.scad": (1, 2),
    "mars5_lid_tube_grommet.scad": (1, 2),
    "nema17_peristaltic_pump.scad": (1, 2, 3),
}

def inspect_stl(path: Path) -> int:
    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError(f"{path.name}: STL is empty or truncated ({len(data)} bytes)")
    if data.lstrip().startswith(b"solid"):
        try:
            text = data.decode("ascii")
        except UnicodeDecodeError as exc:
            raise ValueError(f"{path.name}: malformed ASCII STL") from exc
        final_line = text.rstrip().splitlines()[-1].strip() if text.strip() else ""
        if not final_line.startswith("endsolid"):
            raise ValueError(f"{path.name}: missing endsolid marker")
        facets = 0
        for line in text.splitlines():
            fields = line.strip().split()
            if fields and fields[0] == "facet":
                if len(fields) != 5 or fields[1] != "normal":
                    raise ValueError(f"{path.name}: malformed facet normal")
                values = [float(value) for value in fields[2:]]
                if not all(math.isfinite(value) for value in values):
                    raise ValueError(f"{path.name}: non-finite facet normal")
                facets += 1
            elif fields and fields[0] == "vertex":
                if len(fields) != 4:
                    raise ValueError(f"{path.name}: malformed vertex")
                values = [float(value) for value in fields[1:]]
                if not all(math.isfinite(value) for value in values):
                    raise ValueError(f"{path.name}: non-finite vertex")
        if facets < 1:
            raise ValueError(f"{path.name}: ASCII STL contains no facets")
        return facets
    triangle_count = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + triangle_count * 50
    if triangle_count < 1 or len(data) != expected_size:
        raise ValueError(f"{path.name}: invalid binary STL length/count ({len(data)} bytes, {triangle_count} triangles, expected {expected_size})")
    for offset in range(84, len(data), 50):
        values = struct.unpack_from("<12f", data, offset)
        if not all(math.isfinite(value) for value in values):
            raise ValueError(f"{path.name}: non-finite vertex/normal in triangle at byte {offset}")
    return triangle_count

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openscad", default=shutil.which("openscad"), help="OpenSCAD executable")
    args = parser.parse_args()
    if not args.openscad:
        parser.error("OpenSCAD was not found on PATH")
    version = subprocess.run([args.openscad, "--version"], check=True, text=True, capture_output=True)
    print(version.stdout.strip() or version.stderr.strip())
    failures = []
    with tempfile.TemporaryDirectory(prefix="mars5-cad-") as temp_dir:
        temp = Path(temp_dir)
        for filename, modes in EXPORTS.items():
            source = ROOT / "cad" / filename
            for mode in modes:
                output = temp / f"{source.stem}-part{mode}.stl"
                command = [args.openscad, "-D", f"export_part={mode}", "-o", str(output), str(source)]
                result = subprocess.run(command, text=True, capture_output=True)
                if result.returncode != 0:
                    failures.append(f"{filename} export_part={mode}: OpenSCAD exited {result.returncode}\n{result.stderr}")
                    continue
                try:
                    triangles = inspect_stl(output)
                except (OSError, ValueError) as exc:
                    failures.append(f"{filename} export_part={mode}: {exc}\n{result.stderr}")
                    continue
                print(f"PASS {filename} export_part={mode}: {triangles} triangles")
        # Rigid spring-replacement spacers must fail closed by default.
        guarded_source = ROOT / "cad" / "mars5_direct_carriage_platen.scad"
        disabled_output = temp / "mars5-lockout-disabled.stl"
        disabled_command = [
            args.openscad, "-D", "export_part=2", "-o", str(disabled_output),
            str(guarded_source),
        ]
        disabled = subprocess.run(disabled_command, text=True, capture_output=True)
        disabled_log = disabled.stdout + disabled.stderr
        if disabled.returncode == 0 or "Rigid spring lockout spacers are disabled" not in disabled_log:
            failures.append(
                "mars5_direct_carriage_platen.scad export_part=2: expected the default "
                "spring_lockout safety assertion to reject export, got "
                f"exit {disabled.returncode}\n{disabled_log}"
            )
        else:
            print("PASS mars5_direct_carriage_platen.scad export_part=2: rejected by default")

        enabled_output = temp / "mars5-lockout-explicit-opt-in.stl"
        enabled_command = [
            args.openscad, "-D", "export_part=2", "-D", "spring_lockout=true",
            "-o", str(enabled_output), str(guarded_source),
        ]
        enabled = subprocess.run(enabled_command, text=True, capture_output=True)
        if enabled.returncode != 0:
            failures.append(
                "mars5_direct_carriage_platen.scad export_part=2 with explicit "
                f"spring_lockout=true: OpenSCAD exited {enabled.returncode}\n{enabled.stderr}"
            )
        else:
            try:
                triangles = inspect_stl(enabled_output)
            except (OSError, ValueError) as exc:
                failures.append(
                    f"mars5_direct_carriage_platen.scad explicit lockout opt-in: {exc}\n{enabled.stderr}"
                )
            else:
                print(
                    "PASS mars5_direct_carriage_platen.scad export_part=2 "
                    f"with explicit opt-in: {triangles} triangles"
                )


        # Every CAD part selector must reject unknown modes rather than
        # silently exporting its last/default part.
        for filename in EXPORTS:
            source = ROOT / "cad" / filename
            invalid_output = temp / f"{source.stem}-invalid-selector.stl"
            invalid_command = [
                args.openscad, "-D", "export_part=99", "-o", str(invalid_output),
                str(source),
            ]
            invalid = subprocess.run(invalid_command, text=True, capture_output=True)
            invalid_log = invalid.stdout + invalid.stderr
            if invalid.returncode == 0 or "Unsupported export_part" not in invalid_log:
                failures.append(
                    f"{filename} export_part=99: expected explicit unsupported-mode assertion, "
                    f"got exit {invalid.returncode}\\n{invalid_log}"
                )
            else:
                print(f"PASS {filename} export_part=99: rejected")

    if failures:
        for failure in failures:
            print(f"FAIL {failure}")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
