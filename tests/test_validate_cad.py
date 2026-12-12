from __future__ import annotations

import importlib.util
import struct
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_cad.py"
spec = importlib.util.spec_from_file_location("validate_cad", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def tetrahedron(offset=(0.0, 0.0, 0.0)):
    a = (0.0 + offset[0], 0.0 + offset[1], 0.0 + offset[2])
    b = (1.0 + offset[0], 0.0 + offset[1], 0.0 + offset[2])
    c = (0.0 + offset[0], 1.0 + offset[1], 0.0 + offset[2])
    d = (0.0 + offset[0], 0.0 + offset[1], 1.0 + offset[2])
    return [(a, c, b), (a, b, d), (a, d, c), (b, c, d)]


def write_binary_stl(path: Path, triangles, header=b"solid binary test"):
    content = bytearray(header[:80].ljust(80, b"\0"))
    content.extend(struct.pack("<I", len(triangles)))
    for triangle in triangles:
        values = [0.0, 0.0, 0.0]
        values.extend(value for vertex in triangle for value in vertex)
        content.extend(struct.pack("<12fH", *values, 0))
    path.write_bytes(content)


def test_closed_binary_tetrahedron_is_watertight_and_one_component(tmp_path):
    path = tmp_path / "tetra.stl"
    write_binary_stl(path, tetrahedron(), header=b"solid header is allowed in binary STL")
    stats = module.analyze_stl(path)
    assert stats.triangles == 4
    assert stats.connected_components == 1
    assert stats.boundary_edges == 0
    assert stats.nonmanifold_edges == 0
    assert stats.orientation_conflicts == 0
    assert stats.degenerate_triangles == 0
    assert stats.bounds_min == (0.0, 0.0, 0.0)
    assert stats.bounds_max == (1.0, 1.0, 1.0)


def test_two_closed_tetrahedra_are_counted_as_two_components(tmp_path):
    path = tmp_path / "two-tetrahedra.stl"
    write_binary_stl(path, tetrahedron() + tetrahedron((3.0, 0.0, 0.0)))
    stats = module.analyze_stl(path)
    assert stats.connected_components == 2
    assert [component.triangles for component in stats.components] == [4, 4]
    assert stats.components[0].bounds_min == (0.0, 0.0, 0.0)
    assert stats.components[0].bounds_max == (1.0, 1.0, 1.0)
    assert stats.components[1].bounds_min == (3.0, 0.0, 0.0)
    assert stats.components[1].bounds_max == (4.0, 1.0, 1.0)
    assert stats.boundary_edges == 0
    assert stats.nonmanifold_edges == 0
    assert stats.orientation_conflicts == 0
    assert stats.degenerate_triangles == 0
    assert stats.bounds_max == (4.0, 1.0, 1.0)


def test_open_triangle_reports_boundary_edges(tmp_path):
    path = tmp_path / "open-triangle.stl"
    write_binary_stl(path, [((0, 0, 0), (1, 0, 0), (0, 1, 0))])
    stats = module.analyze_stl(path)
    assert stats.connected_components == 1
    assert stats.boundary_edges == 3
    assert stats.nonmanifold_edges == 0


def test_reversed_tetrahedron_face_reports_orientation_conflicts(tmp_path):
    triangles = tetrahedron()
    first = triangles[0]
    triangles[0] = (first[0], first[2], first[1])
    path = tmp_path / "reversed-tetra.stl"
    write_binary_stl(path, triangles)
    stats = module.analyze_stl(path)
    assert stats.connected_components == 1
    assert stats.boundary_edges == 0
    assert stats.nonmanifold_edges == 0
    assert stats.orientation_conflicts > 0
    assert stats.degenerate_triangles == 0


def test_collinear_triangle_is_reported_as_degenerate(tmp_path):
    path = tmp_path / "degenerate.stl"
    write_binary_stl(path, [((0, 0, 0), (1, 0, 0), (2, 0, 0))])
    stats = module.analyze_stl(path)
    assert stats.degenerate_triangles == 1


def test_ascii_stl_is_supported(tmp_path):
    path = tmp_path / "ascii.stl"
    path.write_text(
        "solid sample\n"
        " facet normal 0 0 1\n"
        "  outer loop\n"
        "   vertex 0 0 0\n"
        "   vertex 1 0 0\n"
        "   vertex 0 1 0\n"
        "  endloop\n"
        " endfacet\n"
        "endsolid sample\n",
        encoding="ascii",
    )
    stats = module.analyze_stl(path)
    assert stats.triangles == 1
    assert stats.boundary_edges == 3


def test_expected_multi_component_exports_are_explicitly_documented():
    assert module.EXPECTED_COMPONENTS[("mars5_carriage_flipper.scad", 1)] == 2
    assert module.EXPECTED_COMPONENTS[("mars5_carriage_flipper.scad", 3)] == 2
    assert module.EXPECTED_COMPONENTS[("mars5_side_station_enclosure.scad", 1)] == 4
    assert module.EXPECTED_COMPONENTS[("mars5_direct_carriage_platen.scad", 2)] == 4

    assert "KNOWN DEFECT / NOT FOR FABRICATION" in module.KNOWN_COMPONENT_NOTICES[("mars5_carriage_flipper.scad", 1)]
    assert "KNOWN DEFECT / NOT FOR FABRICATION" in module.KNOWN_COMPONENT_NOTICES[("mars5_carriage_flipper.scad", 3)]
    assert "UNQUALIFIED ASSEMBLY" in module.KNOWN_COMPONENT_NOTICES[("mars5_side_station_enclosure.scad", 1)]



def test_multi_body_readiness_labels_cannot_be_mistaken_for_single_body_pass():
    known_status, known_notice = module.mesh_readiness_status(
        "mars5_carriage_flipper.scad", 1, 2
    )
    assert known_status == "KNOWN-ISSUE"
    assert "NOT FOR FABRICATION" in known_notice

    lockout_status, lockout_notice = module.mesh_readiness_status(
        "mars5_direct_carriage_platen.scad", 2, 4
    )
    assert lockout_status == "NOT-QUALIFIED"
    assert "NOT FOR INSTALLATION" in lockout_notice
    assert "four independent" in lockout_notice

    # Future expected multi-body exports must not silently fall back to PASS.
    unlisted_status, unlisted_notice = module.mesh_readiness_status(
        "future-assembly.scad", 1, 2
    )
    assert unlisted_status == "NOT-QUALIFIED"
    assert "disconnected bodies" in unlisted_notice

    single_body_status, single_body_notice = module.mesh_readiness_status(
        "mars5_direct_carriage_platen.scad", 1, 1
    )
    assert single_body_status == "PASS"
    assert single_body_notice is None



def test_printer_reference_exports_are_never_labeled_as_fabrication_passes():
    for mode in (0, 1, 2):
        status, notice = module.mesh_readiness_status(
            "mars5_ultra_constraint_reference.scad", mode, 1
        )
        assert status == "REFERENCE-ONLY"
        assert "NON-FABRICATION" in notice



def test_preliminary_carrier_exports_are_never_fabrication_passes():
    assert module.EXPECTED_COMPONENTS[("mars5_pcb_carrier_cassette.scad", 2)] == 3
    assert module.EXPECTED_COMPONENTS[("mars5_pcb_carrier_cassette.scad", 3)] == 3
    for export_part, components in ((1, 1), (2, 3), (3, 3)):
        status, notice = module.mesh_readiness_status(
            "mars5_pcb_carrier_cassette.scad", export_part, components
        )
        assert status == "PRELIMINARY-CONCEPT"
        assert "NOT FOR FABRICATION" in notice
        assert "no printer adapter is modelled" in notice


def test_preliminary_carrier_is_in_existing_cad_ci_matrix():
    assert module.EXPORTS["mars5_pcb_carrier_cassette.scad"] == (1, 2, 3)



def test_preliminary_carrier_assembly_preview_is_compiled_separately():
    assert module.PREVIEW_EXPORTS["mars5_pcb_carrier_cassette.scad"] == 0
    # The preview is not passed through readiness classification as a part.
    assert module.mesh_readiness_status("mars5_pcb_carrier_cassette.scad", 0, 7)[0] == "PRELIMINARY-CONCEPT"


def test_preliminary_bench_cradle_is_not_a_fabrication_pass():
    status, notice = module.mesh_readiness_status(
        "mars5_pcb_bench_cradle.scad", 1, 1
    )
    assert status == "PRELIMINARY-CONCEPT"
    assert "NOT FOR FABRICATION" in notice
    assert "no chemical liner" in notice
    assert module.EXPORTS["mars5_pcb_bench_cradle.scad"] == (1,)
    assert module.PREVIEW_EXPORTS["mars5_pcb_bench_cradle.scad"] == 0


def test_preliminary_carrier_has_matching_guides_and_unthreaded_adjuster_access():
    source = (Path(__file__).resolve().parents[1] / "cad" / "mars5_pcb_carrier_cassette.scad").read_text()
    assert "module pusher_guide_axis_x" in source
    assert "pusher_guide_rear_wall_mm > 0" in source
    assert "pusher_guide_top_web_mm >= pusher_guide_top_web_min_mm" in source
    assert "pusher_guide_body_top_web_mm" in source
    assert "pusher_face_aperture_top_web_mm" in source
    assert "pusher_face_aperture_clearance_z_mm" in source
    assert "pusher_guide_top_web_min_mm = 0.55" in source
    assert "pusher_guide_floor_web_min_mm = 2.00" in source
    assert "pusher_guide_floor_web_mm >= pusher_guide_floor_web_min_mm" in source
    assert "pusher_guide_body_mid_z = pusher_board_mid_z - pusher_shoe_body_drop_mm" in source
    assert "guide_z_mid = pusher_guide_body_mid_z" in source
    assert "pusher_keyway_clearance_mm" in source
    assert "unthreaded" in source.lower()
    assert "no adjuster screw" in source.lower()
    assert module.EXPORTS["mars5_pcb_carrier_cassette.scad"] == (1, 2, 3)
