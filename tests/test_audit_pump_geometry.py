from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_pump_geometry.py"
spec = importlib.util.spec_from_file_location("audit_pump_geometry", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = module
spec.loader.exec_module(module)


def assert_close(actual, expected):
    assert math.isclose(actual, expected, rel_tol=0.0, abs_tol=1e-9)


def test_pump_parameters_are_read_from_source_and_axial_interval_is_feasible():
    audit = module.audit_pump()
    assert_close(audit.rotor_z_offset_min_mm, 0.15)
    assert_close(audit.rotor_z_offset_max_mm, 1.1)
    assert_close(audit.candidate_rotor_z_offset_mm, 0.625)


def test_candidate_balances_bearing_and_cover_clearances_without_web_overlap():
    audit = module.audit_pump()
    assert_close(audit.rotor_plate_to_cover_clearance_mm, 0.625)
    assert_close(audit.bearing_pin_to_stator_web_clearance_mm, 0.475)
    assert_close(audit.bearing_channel_fit_margin_mm, 0.475)
    assert_close(audit.bearing_channel_center_misalignment_mm, 0.875)


def test_pump_radial_occlusion_and_bearing_clearance_are_explicitly_derived():
    audit = module.audit_pump()
    assert_close(audit.roller_to_stator_radial_gap_mm, 1.75)
    assert_close(audit.tube_od_minus_radial_gap_mm, 2.25)
    assert_close(audit.bearing_pin_diametral_clearance_mm, 0.15)


def test_pump_candidate_reports_concentric_clearances_and_axial_retention_window():
    audit = module.audit_pump()
    assert_close(audit.stator_bore_to_hub_radial_clearance_mm, 4.1)
    assert_close(audit.cover_aperture_to_hub_radial_clearance_mm, 1.5)
    assert_close(audit.rotor_arm_extent_radius_mm, 21.5)
    assert_close(audit.cover_aperture_radius_mm, 9.0)
    assert_close(audit.potential_plate_to_cover_capture_overlap_mm, 12.5)
    assert_close(audit.axial_position_window_width_mm, 0.95)
    assert_close(audit.minimum_cover_stop_standoff_mm, 0.15)
    assert any(
        "no positive axial locating/retaining feature is modeled" in assumption
        for assumption in audit.assumptions
    )


def test_assignment_reader_ignores_indented_module_local_assignments():
    assert module.ASSIGNMENT.match("top_level = 3;")
    assert module.ASSIGNMENT.match("  local_value = 4;") is None


def test_expression_reader_rejects_arbitrary_code(tmp_path):
    scad = tmp_path / "unsafe.scad"
    scad.write_text("a = __import__('os').system('true');\n", encoding="utf-8")
    try:
        module.read_scad_parameters(scad)
    except ValueError as exc:
        assert "unsupported OpenSCAD numeric expression" in str(exc)
    else:
        raise AssertionError("arbitrary expression was unexpectedly accepted")


def test_expression_reader_evaluates_ordered_scalar_arithmetic(tmp_path):
    scad = tmp_path / "params.scad"
    scad.write_text(
        "a = 2.0;\n"
        "b = a * 3;\n"
        "c = b + 1 / 2;\n",
        encoding="utf-8",
    )
    values = {}
    for line in scad.read_text().splitlines():
        match = module.ASSIGNMENT.match(line)
        if match:
            name, expression = match.groups()
            values[name] = module._evaluate_numeric_expression(expression, values)
    assert values == {"a": 2.0, "b": 6.0, "c": 6.5}
