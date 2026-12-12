#!/usr/bin/env python3
"""Validate the Mars 5 Ultra constraint-reference manifest; never infer missing geometry."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = ROOT / "cad" / "mars5_ultra_constraint_model.json"
REQUIRED_FRAMES = {"C", "L", "V", "Z", "P", "B", "K", "I", "E", "L0", "BV"}


def load_model(path: Path = DEFAULT_MODEL) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as stream:
            value = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read constraint model {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("constraint model root must be a JSON object")
    return value


def _valid_rotation(matrix: list[list[float]], tolerance: float = 1e-6) -> bool:
    rotation = [row[:3] for row in matrix[:3]]
    for i in range(3):
        for j in range(3):
            dot = sum(rotation[i][k] * rotation[j][k] for k in range(3))
            if not math.isclose(dot, 1.0 if i == j else 0.0, rel_tol=0.0, abs_tol=tolerance):
                return False
    a, b, c = rotation
    determinant = (a[0] * (b[1]*c[2] - b[2]*c[1])
                   - a[1] * (b[0]*c[2] - b[2]*c[0])
                   + a[2] * (b[0]*c[1] - b[1]*c[0]))
    return math.isclose(determinant, 1.0, rel_tol=0.0, abs_tol=tolerance)


def validate_transform(transform_id: str, transform: dict[str, Any], root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    matrix = transform.get("matrix_4x4_mm")
    if matrix is None:
        if transform.get("status") != "UNSET":
            errors.append(f"{transform_id}: null matrix must have status UNSET")
        return errors
    if transform.get("status") != "MEASURED":
        errors.append(f"{transform_id}: a populated transform must have status MEASURED")
    if not isinstance(matrix, list) or len(matrix) != 4:
        errors.append(f"{transform_id}: matrix must have four rows")
        return errors
    if any(not isinstance(row, list) or len(row) != 4 for row in matrix):
        errors.append(f"{transform_id}: every matrix row must have four values")
        return errors
    try:
        numeric = [[float(value) for value in row] for row in matrix]
    except (TypeError, ValueError):
        errors.append(f"{transform_id}: matrix values must be numeric")
        return errors
    if not all(math.isfinite(value) for row in numeric for value in row):
        errors.append(f"{transform_id}: matrix values must be finite")
    if any(not math.isclose(numeric[3][i], expected, rel_tol=0.0, abs_tol=1e-9)
           for i, expected in enumerate((0.0, 0.0, 0.0, 1.0))):
        errors.append(f"{transform_id}: homogeneous matrix last row must be [0, 0, 0, 1]")
    if not _valid_rotation(numeric):
        errors.append(f"{transform_id}: rotation must be orthonormal with determinant +1")
    pos_unc = transform.get("position_uncertainty_mm")
    ang_unc = transform.get("angular_uncertainty_deg")
    if not isinstance(pos_unc, (int, float)) or pos_unc <= 0:
        errors.append(f"{transform_id}: positive position_uncertainty_mm is required")
    if not isinstance(ang_unc, (int, float)) or ang_unc < 0:
        errors.append(f"{transform_id}: angular_uncertainty_deg is required")
    record = transform.get("measurement_record")
    if not isinstance(record, str) or not record:
        errors.append(f"{transform_id}: measurement_record is required for measured transforms")
    else:
        record_path = (root / record).resolve()
        try:
            record_path.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{transform_id}: measurement_record must remain inside the repository")
        else:
            if not record_path.is_file():
                errors.append(f"{transform_id}: measurement_record does not exist: {record}")
    return errors



def validate_service_observations(model: dict[str, Any]) -> list[str]:
    """Validate provenance for service notes without treating them as fit geometry."""
    errors: list[str] = []
    observations = model.get("service_observations", {})
    sources = model.get("source_register", {})
    if not isinstance(observations, dict):
        return ["service_observations must be an object keyed by observation ID"]
    if not isinstance(sources, dict):
        return ["source_register must be an object"]
    for observation_id, item in observations.items():
        if not isinstance(item, dict):
            errors.append(f"{observation_id}: service observation must be an object")
            continue
        if not isinstance(item.get("status"), str) or not item["status"]:
            errors.append(f"{observation_id}: status is required")
        if not isinstance(item.get("evidence_class"), str) or not item["evidence_class"]:
            errors.append(f"{observation_id}: evidence_class is required")
        source_ids = item.get("source_ids")
        if not isinstance(source_ids, list) or not source_ids:
            errors.append(f"{observation_id}: at least one source_id is required")
        else:
            for source_id in source_ids:
                if not isinstance(source_id, str) or source_id not in sources:
                    errors.append(f"{observation_id}: unregistered source_id {source_id!r}")
        for field in ("observations", "limits"):
            values = item.get(field)
            if not isinstance(values, list) or not values or any(not isinstance(value, str) or not value.strip() for value in values):
                errors.append(f"{observation_id}: non-empty {field} text is required")
    return errors

def validate_model(model: dict[str, Any], root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    if model.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if model.get("units") != "mm":
        errors.append("all CAD geometry and transforms must use millimetres")
    target = model.get("target", {})
    if target.get("manufacturer") != "ELEGOO" or target.get("model") != "Mars 5 Ultra":
        errors.append("target must identify the exact ELEGOO Mars 5 Ultra model")
    params = model.get("manufacturer_parameters", {})
    envelope = params.get("external_envelope", {})
    for key in ("length_mm", "width_mm", "height_mm"):
        value = envelope.get(key)
        if not isinstance(value, (int, float)) or value <= 0:
            errors.append(f"external_envelope.{key} must be a positive number")
    lcd = params.get("lcd", {})
    resolution = lcd.get("resolution_px", {})
    pitch = lcd.get("nominal_pixel_pitch_mm", {})
    active = lcd.get("nominal_active_area_mm", {})
    for axis in ("x", "y"):
        pixels, pitch_mm, active_mm = resolution.get(axis), pitch.get(axis), active.get(axis)
        if not isinstance(pixels, int) or pixels <= 0:
            errors.append(f"lcd.resolution_px.{axis} must be a positive integer")
        if not isinstance(pitch_mm, (int, float)) or pitch_mm <= 0:
            errors.append(f"lcd.nominal_pixel_pitch_mm.{axis} must be positive")
        if isinstance(pixels, int) and isinstance(pitch_mm, (int, float)):
            derived = pixels * pitch_mm
            if not isinstance(active_mm, (int, float)) or not math.isclose(derived, active_mm, rel_tol=0.0, abs_tol=1e-9):
                errors.append(f"lcd nominal active area {axis} must equal resolution × nominal pitch ({derived} mm)")
    frames = model.get("reference_frames", {})
    missing_frames = REQUIRED_FRAMES - set(frames)
    if missing_frames:
        errors.append(f"missing reference frames: {', '.join(sorted(missing_frames))}")
    for frame_id in REQUIRED_FRAMES & set(frames):
        frame = frames[frame_id]
        if not frame.get("origin_definition") or not frame.get("axes_definition"):
            errors.append(f"frame {frame_id} must state its origin and axes definition, including unknowns")
    errors.extend(validate_service_observations(model))
    transforms = model.get("transforms", {})
    requirements = model.get("fit_input_requirements", {})
    for transform_id in requirements.get("required_transforms", []):
        if transform_id not in transforms:
            errors.append(f"required transform is absent: {transform_id}")
    for transform_id, transform in transforms.items():
        errors.extend(validate_transform(transform_id, transform, root))
    geometry = model.get("geometry_inputs", {})
    for geometry_id, item in geometry.items():
        if item.get("status") == "AVAILABLE":
            path = item.get("model_path")
            if not isinstance(path, str) or not path:
                errors.append(f"{geometry_id}: AVAILABLE geometry requires model_path")
            else:
                model_path = (root / path).resolve()
                try:
                    model_path.relative_to(root.resolve())
                except ValueError:
                    errors.append(f"{geometry_id}: model_path must remain inside the repository")
                else:
                    if not model_path.is_file():
                        errors.append(f"{geometry_id}: model_path does not exist: {path}")
    if requirements.get("collision_solver_status") != "NOT_IMPLEMENTED":
        errors.append("collision_solver_status must remain NOT_IMPLEMENTED until a solver is validated")
    return errors


def fit_input_gaps(model: dict[str, Any]) -> list[str]:
    """List evidence gaps that block constraint checks; does not compute collisions."""
    gaps: list[str] = []
    requirements = model.get("fit_input_requirements", {})
    transforms = model.get("transforms", {})
    for transform_id in requirements.get("required_transforms", []):
        item = transforms.get(transform_id, {})
        if item.get("status") != "MEASURED" or item.get("matrix_4x4_mm") is None:
            gaps.append(f"measured transform required: {transform_id}")
    geometry = model.get("geometry_inputs", {})
    for geometry_id in requirements.get("required_geometry", []):
        item = geometry.get(geometry_id, {})
        if item.get("status") != "AVAILABLE" or not item.get("model_path"):
            gaps.append(f"measured/source geometry required: {geometry_id}")
    motion = model.get("motion_inputs", {})
    for motion_id in requirements.get("required_motion_inputs", []):
        item = motion.get(motion_id, {})
        if item.get("status") not in {"MEASURED", "DOCUMENTED"}:
            gaps.append(f"motion definition required: {motion_id}")
        elif motion_id == "vat_tilt_sweep" and not item.get("samples"):
            gaps.append(f"motion samples required: {motion_id}")
        elif motion_id == "z_axis_travel" and (item.get("min_mm") is None or item.get("max_mm") is None):
            gaps.append(f"travel limits required: {motion_id}")
        elif motion_id == "build_plate_insertion_path" and not item.get("swept_geometry"):
            gaps.append(f"insertion-path geometry required: {motion_id}")
        elif motion_id == "pcb_transfer_topology" and not item.get("description"):
            gaps.append(f"transfer topology required: {motion_id}")
    return gaps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--check-fit-inputs", action="store_true",
                        help="return 2 while physical transforms, geometry, or motion data are incomplete")
    args = parser.parse_args(argv)
    try:
        model = load_model(args.model)
    except ValueError as exc:
        print(f"MODEL INVALID: {exc}")
        return 1
    root = args.model.resolve().parents[1] if args.model.parent.name == "cad" else ROOT
    errors = validate_model(model, root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    lcd = model["manufacturer_parameters"]["lcd"]["nominal_active_area_mm"]
    print(f"MODEL DATA CONSISTENCY PASS: nominal LCD active area {lcd['x']:.2f} × {lcd['y']:.2f} mm (pixel-count × nominal-pitch arithmetic only)")
    service_count = len(model.get("service_observations", {}))
    print(f"SERVICE TOPOLOGY NOTES: {service_count} source-linked observations (no geometry/transform fit credit)")
    gaps = fit_input_gaps(model)
    if gaps:
        print("PHYSICAL FIT STATUS: NOT TESTABLE")
        print(f"FIT INPUT GAPS: {len(gaps)}")
        for gap in gaps:
            print(f"  BLOCKED: {gap}")
        return 2 if args.check_fit_inputs else 0
    print("FIT INPUTS COMPLETE: inputs exist, but no collision solver is implemented; no fit result is produced.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
