#!/usr/bin/env python3
"""Compile documented OpenSCAD modes and validate STL geometry/topology."""
from __future__ import annotations

import argparse
import math
import shutil
import struct
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
PREVIEW_EXPORTS = {
    "mars5_pcb_carrier_cassette.scad": 0,
    "mars5_pcb_bench_cradle.scad": 0,
}

EXPORTS = {
    "mars5_ultra_pcb_jig.scad": (0, 1, 2),
    "mars5_direct_carriage_platen.scad": (1,),
    "mars5_carriage_flipper.scad": (1, 2, 3),
    "mars5_side_station_enclosure.scad": (1, 2),
    "mars5_lid_tube_grommet.scad": (1, 2),
    "nema17_peristaltic_pump.scad": (1, 2, 3),
    "mars5_ultra_constraint_reference.scad": (0, 1, 2),
    "mars5_pcb_carrier_cassette.scad": (1, 2, 3),
    "mars5_pcb_bench_cradle.scad": (1,),
}

# Multi-component counts are observed from OpenSCAD 2021.01 output. They are
# explicit expected states, not approvals that the parts are assembled or usable.
EXPECTED_COMPONENTS = {
    ("mars5_carriage_flipper.scad", 1): 2,  # yoke export contains two disconnected islands
    ("mars5_carriage_flipper.scad", 3): 2,  # combined exploratory export is not a 3-body assembly
    ("mars5_side_station_enclosure.scad", 1): 4,  # enclosure source documents separate internal/external bodies
    ("mars5_direct_carriage_platen.scad", 2): 4,  # opt-in lockout mode: four independent sleeves
    ("mars5_pcb_carrier_cassette.scad", 2): 3,  # three separate retention clips; concept only
    ("mars5_pcb_carrier_cassette.scad", 3): 3,  # three separate shoe profiles; concept only
}

KNOWN_COMPONENT_NOTICES = {
    ("mars5_carriage_flipper.scad", 1):
        "KNOWN DEFECT / NOT FOR FABRICATION: pivot block and carriage plate are disconnected by a 39 mm X gap",
    ("mars5_carriage_flipper.scad", 3):
        "KNOWN DEFECT / NOT FOR FABRICATION: fork joins pivot block but carriage plate remains disconnected",
    ("mars5_side_station_enclosure.scad", 1):
        "UNQUALIFIED ASSEMBLY: pump pod and two internal supports are separate bodies with no verified fastening",
}
PRELIMINARY_CONCEPT_NOTICES = {
    "mars5_pcb_carrier_cassette.scad": (
        "PRELIMINARY CONCEPT ONLY / NOT FOR FABRICATION OR PRINTER INSTALLATION: "
        "example PCB, clip, shoe and clearance inputs are unverified; no printer adapter is modelled"
    ),
    "mars5_pcb_bench_cradle.scad": (
        "PRELIMINARY CONCEPT ONLY / NOT FOR FABRICATION OR PROCESS USE: "
        "cassette envelope, tray clearances, support locations and heights are unmeasured assumptions; "
        "no chemical liner, retention/indexing or process qualification is provided"
    ),
}
REFERENCE_ONLY_NOTICES = {
    "mars5_ultra_constraint_reference.scad": (
        "NON-FABRICATION REFERENCE GEOMETRY: exported local envelope/marker only; "
        "no printer-relative transforms or factory mating geometry are implied"
    ),
}
UNQUALIFIED_MULTI_BODY_NOTICES = {
    ("mars5_direct_carriage_platen.scad", 2):
        "EXPLICIT OPT-IN ONLY / NOT FOR INSTALLATION: four independent rigid spring-lockout sleeves; "
        "dimensions and carriage load-path/tramming compatibility remain unmeasured and unqualified",
}
VERTEX_TOLERANCE_MM = 1e-5
DEGENERATE_CROSS_SQUARED_LIMIT = 1e-24


class ComponentStats(NamedTuple):
    triangles: int
    bounds_min: tuple[float, float, float]
    bounds_max: tuple[float, float, float]


class MeshStats(NamedTuple):
    triangles: int
    connected_components: int
    boundary_edges: int
    nonmanifold_edges: int
    orientation_conflicts: int
    degenerate_triangles: int
    bounds_min: tuple[float, float, float]
    bounds_max: tuple[float, float, float]
    components: tuple[ComponentStats, ...]


def _read_stl_triangles(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    """Read binary or ASCII STL triangles.

    Binary STL detection uses the count/length contract first. This avoids
    misclassifying a valid binary STL whose 80-byte header begins with "solid".
    """
    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError(f"{path.name}: STL is empty or truncated ({len(data)} bytes)")

    binary_count = struct.unpack_from("<I", data, 80)[0]
    expected_size = 84 + binary_count * 50
    if binary_count >= 1 and len(data) == expected_size:
        triangles = []
        for offset in range(84, len(data), 50):
            values = struct.unpack_from("<12f", data, offset)
            if not all(math.isfinite(value) for value in values):
                raise ValueError(f"{path.name}: non-finite vertex/normal in triangle at byte {offset}")
            triangles.append((
                tuple(values[3:6]),
                tuple(values[6:9]),
                tuple(values[9:12]),
            ))
        return triangles

    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path.name}: malformed ASCII STL or invalid binary STL length/count") from exc
    if not text.lstrip().lower().startswith("solid"):
        raise ValueError(f"{path.name}: neither a valid-length binary STL nor an ASCII STL")

    lines = text.splitlines()
    if not lines or not lines[-1].strip().lower().startswith("endsolid"):
        raise ValueError(f"{path.name}: missing endsolid marker")

    facet_count = 0
    vertices = []
    for line in lines:
        fields = line.strip().split()
        if not fields:
            continue
        if fields[0].lower() == "facet":
            if len(fields) != 5 or fields[1].lower() != "normal":
                raise ValueError(f"{path.name}: malformed facet normal")
            try:
                normal = [float(value) for value in fields[2:]]
            except ValueError as exc:
                raise ValueError(f"{path.name}: malformed facet normal value") from exc
            if not all(math.isfinite(value) for value in normal):
                raise ValueError(f"{path.name}: non-finite facet normal")
            facet_count += 1
        elif fields[0].lower() == "vertex":
            if len(fields) != 4:
                raise ValueError(f"{path.name}: malformed vertex")
            try:
                vertex = tuple(float(value) for value in fields[1:])
            except ValueError as exc:
                raise ValueError(f"{path.name}: malformed vertex coordinate") from exc
            if not all(math.isfinite(value) for value in vertex):
                raise ValueError(f"{path.name}: non-finite vertex")
            vertices.append(vertex)

    if facet_count < 1 or len(vertices) != facet_count * 3:
        raise ValueError(
            f"{path.name}: ASCII STL facet/vertex count mismatch "
            f"({facet_count} facets, {len(vertices)} vertices)"
        )
    return [tuple(vertices[index:index + 3]) for index in range(0, len(vertices), 3)]


def analyze_stl(path: Path) -> MeshStats:
    """Report bounds and mesh topology using 1e-5 mm vertex welding.

    This is a static mesh check, not a fit, printability, strength, or tolerance
    assessment. The very small weld tolerance is for duplicated STL vertices.
    """
    triangles = _read_stl_triangles(path)
    if not triangles:
        raise ValueError(f"{path.name}: STL contains no triangles")

    all_vertices = [vertex for triangle in triangles for vertex in triangle]
    bounds_min = tuple(min(vertex[axis] for vertex in all_vertices) for axis in range(3))
    bounds_max = tuple(max(vertex[axis] for vertex in all_vertices) for axis in range(3))

    def vertex_key(vertex: tuple[float, float, float]) -> tuple[int, int, int]:
        return tuple(int(round(value / VERTEX_TOLERANCE_MM)) for value in vertex)

    parents = list(range(len(triangles)))

    def find(item: int) -> int:
        while parents[item] != item:
            parents[item] = parents[parents[item]]
            item = parents[item]
        return item

    def union(left: int, right: int) -> None:
        left_root, right_root = find(left), find(right)
        if left_root != right_root:
            parents[right_root] = left_root

    edge_faces = {}
    edge_counts = defaultdict(int)
    edge_orientation_sums = defaultdict(int)
    degenerate = 0

    for triangle_index, triangle in enumerate(triangles):
        a, b, c = triangle
        ab = tuple(b[index] - a[index] for index in range(3))
        ac = tuple(c[index] - a[index] for index in range(3))
        cross = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(value * value for value in cross) <= DEGENERATE_CROSS_SQUARED_LIMIT:
            degenerate += 1

        keys = [vertex_key(vertex) for vertex in triangle]
        for index in range(3):
            edge_start = keys[index]
            edge_end = keys[(index + 1) % 3]
            edge = tuple(sorted((edge_start, edge_end)))
            edge_counts[edge] += 1
            edge_orientation_sums[edge] += 1 if (edge_start, edge_end) == edge else -1
            previous_face = edge_faces.get(edge)
            if previous_face is None:
                edge_faces[edge] = triangle_index
            else:
                union(triangle_index, previous_face)

    grouped_triangles = defaultdict(list)
    for index, triangle in enumerate(triangles):
        grouped_triangles[find(index)].append(triangle)

    component_stats = []
    for component_triangles in grouped_triangles.values():
        component_vertices = [
            vertex
            for triangle in component_triangles
            for vertex in triangle
        ]
        component_min = tuple(
            min(vertex[axis] for vertex in component_vertices)
            for axis in range(3)
        )
        component_max = tuple(
            max(vertex[axis] for vertex in component_vertices)
            for axis in range(3)
        )
        component_stats.append(
            ComponentStats(
                triangles=len(component_triangles),
                bounds_min=component_min,
                bounds_max=component_max,
            )
        )
    component_stats.sort(key=lambda component: (
        component.bounds_min,
        component.bounds_max,
        component.triangles,
    ))

    boundary_edges = sum(count == 1 for count in edge_counts.values())
    nonmanifold_edges = sum(count > 2 for count in edge_counts.values())
    orientation_conflicts = sum(
        count == 2 and edge_orientation_sums[edge] != 0
        for edge, count in edge_counts.items()
    )
    return MeshStats(
        triangles=len(triangles),
        connected_components=len(component_stats),
        boundary_edges=boundary_edges,
        nonmanifold_edges=nonmanifold_edges,
        orientation_conflicts=orientation_conflicts,
        degenerate_triangles=degenerate,
        bounds_min=bounds_min,
        bounds_max=bounds_max,
        components=tuple(component_stats),
    )


def inspect_stl(path: Path) -> int:
    """Compatibility helper returning a validated STL triangle count."""
    return analyze_stl(path).triangles


def topology_defects(stats: MeshStats, expected_components: int) -> list[str]:
    defects = []
    if stats.connected_components != expected_components:
        defects.append(
            f"expected {expected_components} connected component(s), got {stats.connected_components}"
        )
    if stats.boundary_edges:
        defects.append(f"{stats.boundary_edges} boundary edge(s)")
    if stats.nonmanifold_edges:
        defects.append(f"{stats.nonmanifold_edges} non-manifold edge(s)")
    if stats.orientation_conflicts:
        defects.append(f"{stats.orientation_conflicts} inconsistent edge orientation(s)")
    if stats.degenerate_triangles:
        defects.append(f"{stats.degenerate_triangles} degenerate triangle(s)")
    return defects


def mesh_readiness_status(
    filename: str, mode: int, connected_components: int
) -> tuple[str, str | None]:
    """Separate mesh integrity from readiness of multi-body exports.

    PASS means only that the export is a structurally valid single-body mesh.
    It is not a physical fit, strength, printability, or installation approval.
    """
    key = (filename, mode)
    if filename in PRELIMINARY_CONCEPT_NOTICES:
        return "PRELIMINARY-CONCEPT", PRELIMINARY_CONCEPT_NOTICES[filename]
    if filename in REFERENCE_ONLY_NOTICES:
        return "REFERENCE-ONLY", REFERENCE_ONLY_NOTICES[filename]
    known_issue = KNOWN_COMPONENT_NOTICES.get(key)
    if known_issue:
        return "KNOWN-ISSUE", known_issue
    if connected_components > 1:
        notice = UNQUALIFIED_MULTI_BODY_NOTICES.get(key)
        if notice is None:
            notice = (
                "UNQUALIFIED MULTI-BODY EXPORT: disconnected bodies require an "
                "explicit assembly/part-boundary review"
            )
        return "NOT-QUALIFIED", notice
    return "PASS", None


def report_mesh(filename: str, mode: int, stats: MeshStats) -> None:
    """Print one consistent mesh/readiness record for every accepted export."""
    status, notice = mesh_readiness_status(
        filename, mode, stats.connected_components
    )
    component_detail = ""
    if stats.connected_components > 1:
        component_detail = "; component bounds=" + repr([
            {
                "triangles": component.triangles,
                "min": component.bounds_min,
                "max": component.bounds_max,
            }
            for component in stats.components
        ])
    print(
        f"{status} {filename} export_part={mode}: {stats.triangles} triangles; "
        f"{stats.connected_components} component(s); watertight; "
        f"orientation conflicts={stats.orientation_conflicts}; "
        f"bounds min={stats.bounds_min}, max={stats.bounds_max}"
        f"{component_detail}"
    )
    if notice:
        print(f"  REVIEW REQUIRED: {notice}")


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
                    failures.append(
                        f"{filename} export_part={mode}: OpenSCAD exited {result.returncode}\n{result.stderr}"
                    )
                    continue
                try:
                    stats = analyze_stl(output)
                except (OSError, ValueError) as exc:
                    failures.append(f"{filename} export_part={mode}: {exc}\n{result.stderr}")
                    continue

                expected = EXPECTED_COMPONENTS.get((filename, mode), 1)
                defects = topology_defects(stats, expected)
                if defects:
                    failures.append(f"{filename} export_part={mode}: " + "; ".join(defects))
                    continue
                report_mesh(filename, mode, stats)

        # Assembly previews are compiled for syntax/geometry coverage but are
        # never treated as fabrication exports or given topology approval.
        for filename, mode in PREVIEW_EXPORTS.items():
            source = ROOT / "cad" / filename
            output = temp / f"{source.stem}-preview.stl"
            command = [args.openscad, "-D", f"export_part={mode}", "-o", str(output), str(source)]
            result = subprocess.run(command, text=True, capture_output=True)
            if result.returncode != 0:
                failures.append(
                    f"{filename} preview export_part={mode}: OpenSCAD exited {result.returncode}\\n{result.stderr}"
                )
                continue
            try:
                stats = analyze_stl(output)
            except (OSError, ValueError) as exc:
                failures.append(f"{filename} preview export_part={mode}: {exc}\\n{result.stderr}")
                continue
            print(
                f"PREVIEW-ONLY {filename} export_part={mode}: {stats.triangles} triangles; "
                f"{stats.connected_components} mesh component(s); no topology/fabrication approval; "
                f"bounds min={stats.bounds_min}, max={stats.bounds_max}"
            )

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
                stats = analyze_stl(enabled_output)
            except (OSError, ValueError) as exc:
                failures.append(
                    f"mars5_direct_carriage_platen.scad explicit lockout opt-in: {exc}\n{enabled.stderr}"
                )
            else:
                defects = topology_defects(stats, 4)
                if defects:
                    failures.append(
                        "mars5_direct_carriage_platen.scad explicit lockout opt-in: "
                        + "; ".join(defects)
                    )
                else:
                    report_mesh(guarded_source.name, 2, stats)

        # Every CAD part selector must reject unknown modes rather than silently exporting a default.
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
                    f"got exit {invalid.returncode}\n{invalid_log}"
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
