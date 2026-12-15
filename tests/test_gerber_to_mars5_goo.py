from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "gerber_to_mars5_goo.py"
spec = importlib.util.spec_from_file_location("gerber_to_mars5_goo", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def make_file(path: Path, data: bytes = b"fixture") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def test_outline_detection_matches_uvtools_names():
    assert module.is_board_outline(Path("fixture-Edge_Cuts.gko"))
    assert module.is_board_outline(Path("fixture-Edge_Cuts.gbr"))
    assert module.is_board_outline(Path("fixture-Outline.gbr"))
    assert not module.is_board_outline(Path("fixture-F_Cu.gtl"))


def test_validation_requires_seed_outline_and_new_output(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board-Edge_Cuts.gko")
    copper = make_file(tmp_path / "board-F_Cu.gtl")
    output = tmp_path / "out.goo"
    assert module.validate_inputs(seed, [outline, copper], output, "TopLeft") == (
        seed.resolve(), [outline.resolve(), copper.resolve()], output.resolve()
    )
    with pytest.raises(ValueError, match="requires a board outline"):
        module.validate_inputs(seed, [copper], output, "TopLeft")
    assert module.validate_inputs(seed, [copper], output, "MiddleCenter")[1] == [copper.resolve()]


def test_validation_rejects_seed_overwrite_duplicate_and_unknown_files(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board.gko")
    copper = make_file(tmp_path / "copper.gtl")
    with pytest.raises(ValueError, match="differ from the seed"):
        module.validate_inputs(seed, [outline, copper], seed, "TopLeft")
    with pytest.raises(ValueError, match="Duplicate"):
        module.validate_inputs(seed, [outline, copper, copper], tmp_path / "out.goo", "TopLeft")
    unknown = make_file(tmp_path / "board.pdf")
    with pytest.raises(ValueError, match="Unsupported"):
        module.validate_inputs(seed, [outline, unknown], tmp_path / "out.goo", "TopLeft")


def test_validation_refuses_existing_output_and_requires_artwork(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board.gko")
    copper = make_file(tmp_path / "copper.gtl")
    existing = make_file(tmp_path / "existing.goo")
    with pytest.raises(FileExistsError, match="already exists"):
        module.validate_inputs(seed, [outline, copper], existing, "TopLeft")
    with pytest.raises(ValueError, match="At least one Gerber artwork"):
        module.validate_inputs(seed, [outline], tmp_path / "out.goo", "TopLeft")


def test_build_command_repeats_filearray_and_preserves_seed_defaults(tmp_path):
    seed = tmp_path / "seed.goo"
    outline = tmp_path / "board outline.gko"
    copper = tmp_path / "board copper.gtl"
    output = tmp_path / "new.goo"
    command = module.build_command("UVtoolsCmd", seed, [outline, copper], output, exposure_time_s=7.5)
    assert command[:4] == ["UVtoolsCmd", "run", str(seed), "PCBExposure"]
    assert command.count("-p") == 7
    assert f"FileArray={outline}" in command
    assert f"FileArray={copper}" in command
    assert "ExposureTime=7.5" in command
    assert "LayerHeight=" not in " ".join(command)
    assert command[-2:] == ["-o", str(output)]


ARCHIVED_FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "references"
    / "prior-art"
    / "qwicktracepcb"
    / "snapshot"
    / "hardware"
    / "exposure-table"
    / "gbr"
)


def test_archived_qwicktrace_gerber_and_excellon_fixture_is_accepted(tmp_path):
    """Exercise the wrapper's real-file path contract without needing a GOO seed."""
    names = [
        "Exposure-control-F_Cu.gbr",
        "Exposure-control-Edge_Cuts.gbr",
        "Exposure-control.drl",
    ]
    inputs = [ARCHIVED_FIXTURE / name for name in names]
    assert all(path.is_file() and path.stat().st_size > 0 for path in inputs)

    seed = make_file(tmp_path / "manufacturer-seed.goo", b"test placeholder; no parser is invoked")
    seed_before = seed.read_bytes()
    output = tmp_path / "qwicktrace-fixture-output.goo"

    checked_seed, checked_inputs, checked_output = module.validate_inputs(
        seed, inputs, output, "TopLeft", merge_files=True
    )
    assert checked_seed == seed.resolve()
    assert checked_inputs == [path.resolve() for path in inputs]
    assert checked_output == output.resolve()
    assert module.is_board_outline(inputs[1])
    assert inputs[-1].suffix.lower() in module.DRILL_EXTENSIONS

    command = module.build_command(
        "UVtoolsCmd", checked_seed, checked_inputs, checked_output,
        anchor="TopLeft", merge_files=True,
    )
    file_array_values = [
        arg.removeprefix("FileArray=")
        for arg in command
        if arg.startswith("FileArray=")
    ]
    assert file_array_values == [str(path.resolve()) for path in inputs]
    assert "MergeFiles=true" in command
    assert seed.read_bytes() == seed_before
    assert not output.exists()


def test_archived_qwicktrace_fixture_retains_gerber_x2_and_drill_metadata():
    expected_markers = {
        "Exposure-control-F_Cu.gbr": "%TF.FileFunction,Copper,L1,Top*%",
        "Exposure-control-B_Cu.gbr": "%TF.FileFunction,Copper,L2,Bot*%",
        "Exposure-control-F_Mask.gbr": "%TF.FileFunction,Soldermask,Top*%",
        "Exposure-control-B_Mask.gbr": "%TF.FileFunction,Soldermask,Bot*%",
        "Exposure-control-F_SilkS.gbr": "%TF.FileFunction,Legend,Top*%",
        "Exposure-control-B_SilkS.gbr": "%TF.FileFunction,Legend,Bot*%",
        "Exposure-control-Edge_Cuts.gbr": "%TF.FileFunction,Profile,NP*%",
    }
    for name, marker in expected_markers.items():
        assert marker in (ARCHIVED_FIXTURE / name).read_text(encoding="ascii")

    drill = (ARCHIVED_FIXTURE / "Exposure-control.drl").read_text(encoding="ascii")
    assert drill.startswith("M48")
    assert "METRIC" in drill.splitlines()
    assert "T1C0.762" in drill


def test_archived_qwicktrace_gbrjob_selects_only_requested_copper_and_profile(tmp_path):
    seed = make_file(tmp_path / "seed.goo", b"placeholder seed; validation only")
    job = ARCHIVED_FIXTURE / "Exposure-control-job.gbrjob"
    drill = ARCHIVED_FIXTURE / "Exposure-control.drl"
    output = tmp_path / "out.goo"

    checked_seed, files, checked_output = module.validate_inputs(
        seed, [job, drill], output, "TopLeft",
        job_file_functions=["Copper,L1,Top"], merge_files=True,
    )
    expected = [
        ARCHIVED_FIXTURE / "Exposure-control-F_Cu.gbr",
        ARCHIVED_FIXTURE / "Exposure-control-Edge_Cuts.gbr",
        drill,
    ]
    assert checked_seed == seed.resolve()
    assert files == [path.resolve() for path in expected]
    assert module.gerber_file_function(expected[0]) == "Copper,L1,Top"
    assert module.gerber_file_function(expected[1]) == "Profile,NP"
    assert checked_output == output.resolve()
    assert job.resolve() not in files
    assert ARCHIVED_FIXTURE / "Exposure-control-B_Cu.gbr" not in files
    assert ARCHIVED_FIXTURE / "Exposure-control-F_Mask.gbr" not in files
    assert ARCHIVED_FIXTURE / "Exposure-control-F_SilkS.gbr" not in files

    command = module.build_command("UVtoolsCmd", checked_seed, files, checked_output, merge_files=True)
    file_array_values = [
        arg.removeprefix("FileArray=")
        for arg in command
        if arg.startswith("FileArray=")
    ]
    assert file_array_values == [str(path.resolve()) for path in expected]
    assert "MergeFiles=true" in command
    assert all(value != str(job.resolve()) for value in file_array_values)
    assert seed.read_bytes() == b"placeholder seed; validation only"
    assert not output.exists()


def test_excellon_requires_merge_files_for_subtractive_drill_geometry(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board-Edge_Cuts.gbr", b"%TF.FilePolarity,Positive*%")
    copper = make_file(tmp_path / "board-F_Cu.gbr", b"%TF.FilePolarity,Positive*%")
    drill = make_file(tmp_path / "board.drl")
    output = tmp_path / "out.goo"

    with pytest.raises(ValueError, match="require --merge-files"):
        module.validate_inputs(seed, [outline, copper, drill], output, "TopLeft")

    _, files, _ = module.validate_inputs(
        seed, [outline, copper, drill], output, "TopLeft", merge_files=True
    )
    assert files == [outline.resolve(), copper.resolve(), drill.resolve()]


def test_negative_gerber_x2_file_polarity_is_rejected_for_manual_inputs(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board-Edge_Cuts.gbr", b"%TF.FilePolarity,Positive*%")
    negative_mask = make_file(
        tmp_path / "mask-F_Mask.gbr",
        b"\n".join([b"%TF.FileFunction,Soldermask,Top*%", b"%TF.FilePolarity,Negative*%", b"%FSLAX46Y46*%", ]),
    )
    with pytest.raises(ValueError, match="TF.FilePolarity"):
        module.validate_inputs(
            seed, [outline, negative_mask], tmp_path / "out.goo", "TopLeft"
        )


def test_gbrjob_requires_explicit_file_function_selection(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    job = ARCHIVED_FIXTURE / "Exposure-control-job.gbrjob"
    with pytest.raises(ValueError, match="requires at least one explicit"):
        module.validate_inputs(seed, [job], tmp_path / "out.goo", "TopLeft")


def test_gbrjob_rejects_top_and_bottom_copper_in_one_output(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    job = ARCHIVED_FIXTURE / "Exposure-control-job.gbrjob"
    drill = ARCHIVED_FIXTURE / "Exposure-control.drl"
    with pytest.raises(ValueError, match="separate invocations and separate GOO files"):
        module.validate_inputs(
            seed, [job, drill], tmp_path / "both-sides.goo", "TopLeft",
            job_file_functions=["Copper,L1,Top", "Copper,L2,Bot"],
            merge_files=True,
        )


def test_direct_gerber_inputs_reject_top_and_bottom_headers_together(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board-Edge_Cuts.gbr")
    top = make_file(tmp_path / "board-F_Cu.gbr", b"%TF.FileFunction,Copper,L1,Top*%")
    bottom = make_file(tmp_path / "board-B_Cu.gbr", b"%TF.FileFunction,Copper,L2,Bot*%")
    with pytest.raises(ValueError, match="separate invocations and separate GOO files"):
        module.validate_inputs(
            seed, [outline, top, bottom], tmp_path / "both-sides.goo", "TopLeft"
        )


def test_gbrjob_rejects_unknown_file_function_selection(tmp_path):
    seed = make_file(tmp_path / "seed.goo")
    job = ARCHIVED_FIXTURE / "Exposure-control-job.gbrjob"
    with pytest.raises(ValueError, match="not found"):
        module.validate_inputs(
            seed, [job], tmp_path / "out.goo", "TopLeft",
            job_file_functions=["Copper,L99,Top"],
        )


def test_kicad_profile_job_shorthand_matches_profile_np_header():
    assert module.job_file_function_matches_header("Profile", "Profile,NP")
    assert module.job_file_function_matches_header("Copper,L1,Top", "Copper,L1,Top")
    assert not module.job_file_function_matches_header("Copper,L1,Top", "Copper,L2,Top")
    assert not module.job_file_function_matches_header("Profile", "Copper,L1,Top")


def test_gbrjob_rejects_manifest_filefunction_mismatch(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    actual = make_file(
        project / "top-copper.gbr",
        b"\n".join([
            b"%TF.FileFunction,Copper,L1,Top*%",
            b"%TF.FilePolarity,Positive*%",
            b"%FSLAX46Y46*%",
        ]),
    )
    job = project / "mismatch.gbrjob"
    job.write_text(
        '{"FilesAttributes":[{"Path":"top-copper.gbr","FileFunction":"Copper,L2,Bot"}]}',
        encoding="utf-8",
    )
    seed = make_file(tmp_path / "seed.goo")
    with pytest.raises(ValueError, match="does not match the referenced Gerber X2 header"):
        module.validate_inputs(
            seed, [job], tmp_path / "out.goo", "MiddleCenter",
            job_file_functions=["Copper,L2,Bot"],
        )


def test_gbrjob_rejects_selected_negative_file_polarity(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    copper = make_file(project / "copper.gbr", b"%MOMM*%")
    profile = make_file(project / "Edge_Cuts.gbr", b"%MOMM*%")
    job = project / "negative.gbrjob"
    job.write_text(
        '{"FilesAttributes":['
        '{"Path":"copper.gbr","FileFunction":"Soldermask,Top","FilePolarity":"Negative"},'
        '{"Path":"Edge_Cuts.gbr","FileFunction":"Profile,NP","FilePolarity":"Positive"}'
        ']}',
        encoding="utf-8",
    )
    seed = make_file(tmp_path / "seed.goo")
    with pytest.raises(ValueError, match="does not map this job attribute"):
        module.validate_inputs(
            seed, [job], tmp_path / "out.goo", "TopLeft",
            job_file_functions=["Soldermask,Top"],
        )


def test_gbrjob_rejects_parent_path_traversal(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    job = project / "board.gbrjob"
    job.write_text(
        '{"FilesAttributes":[{"Path":"../outside.gbr","FileFunction":"Copper,L1,Top"}]}',
        encoding="utf-8",
    )
    seed = make_file(tmp_path / "seed.goo")
    with pytest.raises(ValueError, match="relative and stay inside"):
        module.validate_inputs(
            seed, [job], tmp_path / "out.goo", "TopLeft",
            job_file_functions=["Copper,L1,Top"],
        )


def test_gbrjob_rejects_symlink_escape_from_project_directory(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    outside = make_file(tmp_path / "outside.gbr")
    link = project / "linked-copper.gbr"
    link.symlink_to(outside)
    job = project / "symlink.gbrjob"
    job.write_text(
        '{"FilesAttributes":[{"Path":"linked-copper.gbr","FileFunction":"Copper,L1,Top"}]}',
        encoding="utf-8",
    )
    seed = make_file(tmp_path / "seed.goo")
    with pytest.raises(ValueError, match="escapes its project directory"):
        module.validate_inputs(
            seed, [job], tmp_path / "out.goo", "MiddleCenter",
            job_file_functions=["Copper,L1,Top"],
        )


def test_gbrjob_rejects_absolute_paths_and_empty_file_lists(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    seed = make_file(tmp_path / "seed.goo")

    absolute = project / "absolute.gbrjob"
    absolute.write_text(
        '{"FilesAttributes":[{"Path":"/etc/passwd","FileFunction":"Copper,L1,Top"}]}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="relative and stay inside"):
        module.validate_inputs(
            seed, [absolute], tmp_path / "out.goo", "TopLeft",
            job_file_functions=["Copper,L1,Top"],
        )

    empty = project / "empty.gbrjob"
    empty.write_text('{"FilesAttributes":[]}', encoding="utf-8")
    with pytest.raises(ValueError, match="no non-empty FilesAttributes"):
        module.validate_inputs(
            seed, [empty], tmp_path / "out.goo", "TopLeft",
            job_file_functions=["Copper,L1,Top"],
        )


def test_protel_extensions_reject_top_and_bottom_without_x2_headers(tmp_path):
    # Audit 2026-12-15: side detection read only X2 headers, so header-less
    # .gtl + .gbl artwork was superimposed into one output without error.
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board-Edge_Cuts.gko")
    top = make_file(tmp_path / "board.gtl")
    bottom = make_file(tmp_path / "board.gbl")
    with pytest.raises(ValueError, match="separate invocations"):
        module.validate_inputs(seed, [outline, top, bottom], tmp_path / "both.goo", "TopLeft")
    for one_side in ([top, make_file(tmp_path / "board.gts")], [bottom, make_file(tmp_path / "board.gbs")]):
        assert module.validate_inputs(
            seed, [outline, *one_side], tmp_path / "one.goo", "TopLeft"
        )[1] == [outline.resolve(), *(item.resolve() for item in one_side)]


def test_x1_comment_form_attributes_are_read(tmp_path):
    # The Gerber specification's X1-compatible attribute comments (written by
    # KiCad when extended X2 output is disabled) must feed the same guards.
    top = make_file(tmp_path / "board-F_Cu.gbr", b"G04 #@! TF.FileFunction,Copper,L1,Top*\n%ADD10C,0.1*%\n")
    assert module.gerber_file_function(top) == "Copper,L1,Top"
    seed = make_file(tmp_path / "seed.goo")
    outline = make_file(tmp_path / "board-Edge_Cuts.gko")
    bottom = make_file(tmp_path / "board-B_Cu.gbr", b"G04 #@! TF.FileFunction,Copper,L2,Bot*\n")
    with pytest.raises(ValueError, match="separate invocations"):
        module.validate_inputs(seed, [outline, top, bottom], tmp_path / "both.goo", "TopLeft")
    negative = make_file(
        tmp_path / "neg-F_Cu.gbr",
        b"G04 #@! TF.FileFunction,Copper,L1,Top*\nG04 #@! TF.FilePolarity,Negative*\n",
    )
    with pytest.raises(ValueError, match="FilePolarity"):
        module.validate_inputs(seed, [outline, negative], tmp_path / "neg.goo", "TopLeft")
