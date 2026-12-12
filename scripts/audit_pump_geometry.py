#!/usr/bin/env python3
"""Derive a conservative axial-fit envelope for the peristaltic pump CAD.

This is a source-parameter arithmetic review, not a solid-intersection,
material, tolerance, motor, flow, or pump qualification.
"""
from __future__ import annotations

import argparse
import ast
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CAD = ROOT / "cad" / "nema17_peristaltic_pump.scad"
ASSIGNMENT = re.compile(r"^([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(.*?)\s*;\s*(?://.*)?$")


def _evaluate_numeric_expression(expression: str, values: dict[str, float]) -> float:
    """Evaluate only numeric literals, names, unary signs and + - * /."""
    tree = ast.parse(expression, mode="eval")

    def evaluate(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in values:
            return values[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            operand = evaluate(node.operand)
            return operand if isinstance(node.op, ast.UAdd) else -operand
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if right == 0:
                raise ValueError("division by zero in OpenSCAD parameter")
            return left / right
        raise ValueError(f"unsupported OpenSCAD numeric expression: {expression!r}")

    result = evaluate(tree)
    if not math.isfinite(result):
        raise ValueError(f"non-finite OpenSCAD parameter expression: {expression!r}")
    return result


def read_scad_parameters(path: Path) -> dict[str, float]:
    """Read numeric top-level assignments in source order, without executing SCAD."""
    values: dict[str, float] = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = ASSIGNMENT.match(line)
        if not match:
            continue
        name, expression = match.groups()
        if name.startswith("$"):
            continue
        try:
            values[name] = _evaluate_numeric_expression(expression, values)
        except (SyntaxError, ValueError) as exc:
            raise ValueError(
                f"{path.name}:{line_number}: cannot evaluate parameter {name}: {exc}"
            ) from exc
    required = {
        "tube_id", "tube_od", "bearing_od", "bearing_id", "bearing_h",
        "rotor_orbit_r", "rotor_hub_d", "rotor_arm_center_d",
        "rotor_bearing_pad_extra_d", "stator_floor_h", "stator_center_bore_d",
        "tube_channel_clearance", "rotor_plate_h", "rotor_pin_extra_h",
        "bearing_pin_diametral_clearance", "front_cover_h", "front_cover_center_bore_d", "housing_outer_w",
        "housing_h", "tube_channel_center_z", "rotor_hub_h",
        "nema_bolt_sp", "shaft_d", "shaft_flat_d", "stator_inner_r",
    }
    missing = required - values.keys()
    if missing:
        raise ValueError(f"Missing top-level pump CAD parameters: {', '.join(sorted(missing))}")
    return values


@dataclass(frozen=True)
class PumpAxialAudit:
    stator_orientation: str
    rotor_z_offset_min_mm: float
    rotor_z_offset_max_mm: float
    candidate_rotor_z_offset_mm: float
    rotor_bearing_center_z_mm: float
    stator_tube_channel_center_z_mm: float
    bearing_channel_center_misalignment_mm: float
    bearing_channel_fit_margin_mm: float
    rotor_plate_to_cover_clearance_mm: float
    bearing_pin_to_stator_web_clearance_mm: float
    roller_to_stator_radial_gap_mm: float
    tube_od_minus_radial_gap_mm: float
    bearing_pin_diametral_clearance_mm: float
    stator_bore_to_hub_radial_clearance_mm: float
    cover_aperture_to_hub_radial_clearance_mm: float
    rotor_arm_extent_radius_mm: float
    cover_aperture_radius_mm: float
    potential_plate_to_cover_capture_overlap_mm: float
    axial_position_window_width_mm: float
    minimum_cover_stop_standoff_mm: float
    hub_reach_from_motor_mount_to_hub_bottom_mm: float
    assumptions: tuple[str, ...]


def audit_pump(path: Path = DEFAULT_CAD) -> PumpAxialAudit:
    p = read_scad_parameters(path)
    tube_channel_h = p["tube_od"] + p["tube_channel_clearance"]
    bearing_channel_half_margin = (p["bearing_h"] - tube_channel_h) / 2.0
    if bearing_channel_half_margin < 0:
        raise ValueError("bearing height is shorter than the tube-channel opening")

    # Candidate arrangement: turn the stator over so the open face is at z=0,
    # with its original base web at the far end. Rotor pins must not protrude
    # into that web; the bearing must still span the tube channel axially.
    stator_channel_center_global = p["housing_h"] - p["tube_channel_center_z"]
    stator_web_near_face_global = p["housing_h"] - p["stator_floor_h"]
    rotor_bearing_center_local = p["rotor_plate_h"] + p["bearing_h"] / 2.0
    rotor_pin_tip_local = p["rotor_plate_h"] + p["bearing_h"] + p["rotor_pin_extra_h"]

    pin_web_upper_bound = stator_web_near_face_global - rotor_pin_tip_local
    channel_lower_bound = (
        stator_channel_center_global
        - rotor_bearing_center_local
        - bearing_channel_half_margin
    )
    channel_upper_bound = (
        stator_channel_center_global
        - rotor_bearing_center_local
        + bearing_channel_half_margin
    )
    offset_min = max(0.0, channel_lower_bound)
    offset_max = min(pin_web_upper_bound, channel_upper_bound)
    if offset_min > offset_max:
        raise ValueError(
            "No axial offset satisfies cover-side placement, bearing/channel overlap, "
            "and bearing-pin clearance from the stator web"
        )

    # Midpoint balances the two limiting clearances for the current geometry.
    offset = (offset_min + offset_max) / 2.0
    bearing_center = offset + rotor_bearing_center_local
    channel_misalignment = abs(bearing_center - stator_channel_center_global)
    channel_fit_margin = bearing_channel_half_margin - channel_misalignment
    cover_clearance = offset
    pin_web_clearance = pin_web_upper_bound - offset
    radial_gap = p["stator_inner_r"] - (p["rotor_orbit_r"] + p["bearing_od"] / 2.0)
    pin_diametral = p["bearing_pin_diametral_clearance"]
    stator_bore_to_hub_radial = (p["stator_center_bore_d"] - p["rotor_hub_d"]) / 2.0
    cover_aperture_to_hub_radial = (p["front_cover_center_bore_d"] - p["rotor_hub_d"]) / 2.0
    rotor_arm_extent = p["rotor_orbit_r"] + (
        p["bearing_id"] + p["rotor_bearing_pad_extra_d"]
    ) / 2.0
    cover_aperture_radius = p["front_cover_center_bore_d"] / 2.0
    potential_capture_overlap = rotor_arm_extent - cover_aperture_radius
    axial_window_width = offset_max - offset_min
    hub_reach = p["housing_h"] - offset

    return PumpAxialAudit(
        stator_orientation="inverted 180 degrees about the XY plane (candidate only)",
        rotor_z_offset_min_mm=offset_min,
        rotor_z_offset_max_mm=offset_max,
        candidate_rotor_z_offset_mm=offset,
        rotor_bearing_center_z_mm=bearing_center,
        stator_tube_channel_center_z_mm=stator_channel_center_global,
        bearing_channel_center_misalignment_mm=channel_misalignment,
        bearing_channel_fit_margin_mm=channel_fit_margin,
        rotor_plate_to_cover_clearance_mm=cover_clearance,
        bearing_pin_to_stator_web_clearance_mm=pin_web_clearance,
        roller_to_stator_radial_gap_mm=radial_gap,
        tube_od_minus_radial_gap_mm=p["tube_od"] - radial_gap,
        bearing_pin_diametral_clearance_mm=pin_diametral,
        stator_bore_to_hub_radial_clearance_mm=stator_bore_to_hub_radial,
        cover_aperture_to_hub_radial_clearance_mm=cover_aperture_to_hub_radial,
        rotor_arm_extent_radius_mm=rotor_arm_extent,
        cover_aperture_radius_mm=cover_aperture_radius,
        potential_plate_to_cover_capture_overlap_mm=potential_capture_overlap,
        axial_position_window_width_mm=axial_window_width,
        minimum_cover_stop_standoff_mm=offset_min,
        hub_reach_from_motor_mount_to_hub_bottom_mm=hub_reach,
        assumptions=(
            "stator is inverted; the original floor web is at the motor-mount end",
            "front cover is outside the stator open face at the z=0 datum",
            "rotor bearing pins point toward the stator web",
            "only axial channel coverage and pin/web clearance are considered",
            "no positive axial locating/retaining feature is modeled; the rotor may move within the calculated axial window",
            "a cover-based lower stop at z=0 would lie 0.15 mm outside the bearing/channel fit window; a standoff or alternate locator is needed",
            "cover/arm overlap is only geometric capture potential, not verified fastening or retention",
            "the model omits actual bearing bodies, tube path, shaft length, fasteners, fits, tolerances and load",
        ),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cad", type=Path, default=DEFAULT_CAD)
    args = parser.parse_args()
    try:
        result = audit_pump(args.cad)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    import json
    print(json.dumps(asdict(result), indent=2))
    print(
        "[NOT QUALIFIED] This is a candidate axial envelope only. "
        "It is not a pump assembly, interference, performance, or fabrication validation."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
