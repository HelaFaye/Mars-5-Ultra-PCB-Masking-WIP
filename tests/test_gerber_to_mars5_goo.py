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
    with pytest.raises(ValueError, match="At least one artwork"):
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
