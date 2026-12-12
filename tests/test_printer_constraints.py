from __future__ import annotations
import importlib.util
import math
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_printer_constraints.py"
spec = importlib.util.spec_from_file_location("validate_printer_constraints", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = module
spec.loader.exec_module(module)


def test_committed_constraint_manifest_is_structurally_valid():
    model = module.load_model()
    assert module.validate_model(model) == []


def test_published_lcd_area_is_derived_from_pixel_count_and_pitch():
    model = module.load_model()
    lcd = model["manufacturer_parameters"]["lcd"]
    assert math.isclose(lcd["resolution_px"]["x"] * lcd["nominal_pixel_pitch_mm"]["x"], 153.36, rel_tol=0.0, abs_tol=1e-9)
    assert math.isclose(lcd["resolution_px"]["y"] * lcd["nominal_pixel_pitch_mm"]["y"], 77.76, rel_tol=0.0, abs_tol=1e-9)
    assert lcd["nominal_active_area_mm"] == {"x": 153.36, "y": 77.76}


def test_all_printer_relative_transforms_are_explicitly_unset():
    model = module.load_model()
    assert set(model["transforms"]) == {"C_from_L", "C_from_V", "C_from_Z", "Z_from_P", "P_from_B", "K_from_B", "P_from_K"}
    assert all(item["matrix_4x4_mm"] is None for item in model["transforms"].values())
    gaps = module.fit_input_gaps(model)
    assert any("C_from_L" in gap for gap in gaps)
    assert any("C_from_V" in gap for gap in gaps)


def test_design_values_remain_assumptions_not_manufacturer_dimensions():
    model = module.load_model()
    assumptions = {item["id"]: item for item in model["current_design_assumptions"]}
    assert assumptions["vat_outer_x"]["value_mm"] == 236.0
    assert assumptions["vat_outer_x"]["evidence"] == "ASSUMPTION"
    assert assumptions["carriage_post_pitch_x"]["value_mm"] == 110.0
    assert assumptions["carriage_post_pitch_x"]["evidence"] == "ASSUMPTION"


def test_service_gap_is_labeled_diagnostic_not_tolerance():
    model = module.load_model()
    reference = model["manufacturer_parameters"]["z_motor_service_reference"]
    assert reference["lead_screw_to_rear_cover_gap_mm"] == 4.6
    assert reference["evidence"] == "MANUFACTURER_SERVICE_DIAGNOSTIC_ONLY"
    assert "Not an assembly nominal" in reference["interpretation"]


def test_a_measured_transform_requires_uncertainty_and_record():
    model = module.load_model()
    transform = model["transforms"]["C_from_L"]
    transform.update({
        "matrix_4x4_mm": [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],
        "status": "MEASURED",
    })
    errors = module.validate_transform("C_from_L", transform)
    assert any("position_uncertainty_mm" in error for error in errors)
    assert any("measurement_record" in error for error in errors)


def test_reflected_transform_is_rejected():
    transform = {
        "matrix_4x4_mm": [[-1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],
        "status": "MEASURED",
        "position_uncertainty_mm": 0.05,
        "angular_uncertainty_deg": 0.1,
        "measurement_record": "measurements/example.json",
    }
    errors = module.validate_transform("bad_reflection", transform)
    assert any("orthonormal with determinant +1" in error for error in errors)


def test_fit_input_check_fails_closed_until_physical_evidence_exists(capsys):
    model = module.load_model()
    gaps = module.fit_input_gaps(model)
    assert len(gaps) >= 10
    assert any("factory_tilt_linkage_and_sweep" in gap for gap in gaps)
    assert any("vat_tilt_sweep" in gap for gap in gaps)
    assert module.main(["--check-fit-inputs"]) == 2
    assert "PHYSICAL FIT STATUS: NOT TESTABLE" in capsys.readouterr().out


def test_reference_model_does_not_claim_a_collision_solver():
    model = module.load_model()
    assert model["fit_input_requirements"]["collision_solver_status"] == "NOT_IMPLEMENTED"
    assert module.fit_input_gaps(model)



def test_local_reference_frames_are_not_physical_printer_transforms():
    model = module.load_model()
    frames = model["reference_frames"]
    assert frames["C"]["evidence_status"] == "UNSET"
    assert frames["I"]["evidence_status"] == "SOFTWARE_CONVENTION"
    assert "I" not in model["transforms"]
    assert frames["L"]["evidence_status"] == "PROPOSED_NOT_MEASURED"
    assert frames["E"]["evidence_status"] == "PUBLISHED_DIMENSIONS_LOCAL_ONLY"
    assert frames["L0"]["evidence_status"] == "CALCULATED_LOCAL_ONLY"
    assert frames["BV"]["evidence_status"] == "MANUFACTURER_DIMENSIONS_LOCAL_ONLY"
    assert not {"E", "L0", "BV"} & set(model["transforms"])



def test_service_observations_are_source_linked_and_do_not_satisfy_fit_inputs():
    model = module.load_model()
    observations = model["service_observations"]
    assert len(observations) == 3
    for item in observations.values():
        assert item["status"] == "MANUFACTURER_SERVICE_TOPOLOGY_ONLY"
        assert item["source_ids"]
        assert all(source_id in model["source_register"] for source_id in item["source_ids"])
        assert item["observations"]
        assert item["limits"]
    assert all(item["status"] == "MISSING" for item in model["geometry_inputs"].values())
    assert all(item["matrix_4x4_mm"] is None for item in model["transforms"].values())
    assert model["motion_inputs"]["vat_tilt_sweep"]["status"] == "UNKNOWN"
    assert len(module.fit_input_gaps(model)) == 18
    assert model["service_observations"]["x_axis_crank_and_limit_switch"]["linkage_to_vat_tilt_status"] == "UNVERIFIED"


def test_service_observation_rejects_unregistered_source():
    model = module.load_model()
    model["service_observations"]["vat_tank_and_release_film"]["source_ids"].append("not_in_source_register")
    errors = module.validate_service_observations(model)
    assert any("unregistered source_id" in error for error in errors)


def test_preliminary_carrier_frame_and_dock_remain_unmeasured():
    model = module.load_model()
    frame = model["reference_frames"]["K"]
    assert frame["name"] == "PCB carrier cassette"
    assert frame["evidence_status"] == "PRELIMINARY_NOT_MEASURED"
    for transform_id in ("K_from_B", "P_from_K"):
        transform = model["transforms"][transform_id]
        assert transform["matrix_4x4_mm"] is None
        assert transform["status"] == "UNSET"
    geometry = model["geometry_inputs"]["preliminary_carrier_and_docking_adapter"]
    assert geometry["status"] == "MISSING"
    assert geometry["model_path"] is None
    assert geometry["concept_model_path"] == "cad/mars5_pcb_carrier_cassette.scad"
    assert len(module.fit_input_gaps(model)) == 18


def test_pusher_guide_geometry_is_assumed_and_thread_hardware_remains_unselected():
    model = module.load_model()
    params = model["preliminary_carrier_concept"]["design_parameters_mm"]
    assert params["pusher_guide_clearance"]["value_mm"] == 0.2
    assert params["pusher_guide_clearance"]["evidence"] == "ASSUMPTION"
    assert params["pusher_keyway_clearance"]["value_mm"] == 0.15
    assert params["pusher_face_aperture_clearance"]["value_mm"] == 0.2
    assert params["pusher_guide_rear_wall"]["value_mm"] == 2.5
    assert params["pusher_guide_rear_wall"]["evidence"] == "STATIC_VERIFIED"
    assert params["pusher_shoe_body_drop"]["value_mm"] == 0.6
    assert params["pusher_shoe_body_drop"]["evidence"] == "ASSUMPTION"
    assert params["pusher_face_aperture_clearance_z"]["value_mm"] == 0.05
    assert params["pusher_guide_body_top_web"]["value_mm"] == 0.85
    assert params["pusher_face_aperture_top_web"]["value_mm"] == 0.6
    assert params["pusher_guide_top_web"]["value_mm"] == 0.6
    assert params["pusher_guide_top_web"]["evidence"] == "STATIC_VERIFIED"
    assert params["pusher_guide_top_web_min"]["value_mm"] == 0.55
    assert params["pusher_guide_floor_web"]["value_mm"] == 3.4
    assert params["pusher_guide_floor_web_min"]["value_mm"] == 2.0
    assert params["pusher_shoe_face_body_overlap"]["value_mm"] == 0.4
    assert params["pusher_shoe_min_face_body_overlap"]["value_mm"] == 0.2
    assert params["pusher_guide_profile"]["evidence"] == "PRELIMINARY_CONCEPT_ONLY"
    assert "unthreaded" in params["pusher_adjuster_access"]["value"]
    limits = model["preliminary_carrier_concept"]["limits"]
    assert any("No captured-thread cartridge" in item for item in limits)
    assert len(module.fit_input_gaps(model)) == 18
