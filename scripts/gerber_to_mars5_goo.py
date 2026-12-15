#!/usr/bin/env python3
"""Run UVtools' native PCBExposure operation on Gerber/Excellon inputs and a Mars 5 Ultra seed.

The command shape is source-reviewed against UVtools v7.2.1. A real Mars 5 Ultra
seed and runtime verification are still required. This script never contacts or
controls a printer.
"""
from __future__ import annotations

import argparse
import json
import math
import shlex
import shutil
import subprocess
from pathlib import Path

VALID_EXTENSIONS = {".gbr", ".gko", ".gtl", ".gto", ".gts", ".gbl", ".gbo", ".gbs", ".gml", ".drl", ".xln"}
OUTLINE_SUFFIXES = ("edge_cuts", "edge-cuts", "edge.cuts", "outline", "profile")
DRILL_EXTENSIONS = {".drl", ".xln"}
ANCHORS = ("TopLeft", "MiddleCenter", "None")
# Protel/Altium layer extensions with a fixed board side. They identify the side even
# when a file carries no Gerber X2 FileFunction attribute.
TOP_SIDE_EXTENSIONS = {".gtl", ".gto", ".gts"}
BOTTOM_SIDE_EXTENSIONS = {".gbl", ".gbo", ".gbs"}


def is_board_outline(path: Path) -> bool:
    """Match the UVtools v7.2.1 PCBExposure outline detection rule."""
    if path.suffix.lower() == ".gko":
        return True
    return path.stem.lower().endswith(OUTLINE_SUFFIXES)


def expand_gbrjob_inputs(
    inputs: list[Path],
    selected_file_functions: list[str] | None = None,
) -> list[Path]:
    """Expand one .gbrjob into explicitly selected, safe Gerber paths.

    The caller must select exact FileFunction values (e.g. "Copper,L1,Top").
    Profile/outline files are included automatically. This deliberately excludes
    solder-mask, paste, legend, and other artwork unless explicitly selected.

    UVtools v7.2.1's FileArray constructor does not import the .gbrjob
    FilePolarity attribute, and PCBExposureFile.InvertPolarity defaults false.
    Selected negative-polarity job layers are therefore rejected.
    """
    expanded: list[Path] = []
    manifest_count = 0
    requested = {
        value.strip().casefold()
        for value in (selected_file_functions or [])
        if value.strip()
    }
    if len(requested) != len(selected_file_functions or []):
        raise ValueError("FileFunction selections must be non-empty and unique")

    for item in inputs:
        if item.suffix.lower() != ".gbrjob":
            expanded.append(item)
            continue

        manifest_count += 1
        if manifest_count > 1:
            raise ValueError("Only one .gbrjob manifest may be supplied")
        if not requested:
            raise ValueError(
                "A .gbrjob manifest requires at least one explicit --job-file-function "
                "selection (for example: --job-file-function 'Copper,L1,Top')"
            )
        try:
            manifest = json.loads(item.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Unable to read Gerber Job File: {item}: {exc}") from exc

        attributes = manifest.get("FilesAttributes") if isinstance(manifest, dict) else None
        if not isinstance(attributes, list) or not attributes:
            raise ValueError(f"Gerber Job File has no non-empty FilesAttributes list: {item}")

        available_functions = {
            attribute.get("FileFunction", "").strip().casefold()
            for attribute in attributes
            if isinstance(attribute, dict) and isinstance(attribute.get("FileFunction"), str)
        }
        missing_functions = requested - available_functions
        if missing_functions:
            raise ValueError(
                "Requested Gerber Job FileFunction value(s) not found: "
                + ", ".join(sorted(missing_functions))
            )

        base_dir = item.parent.resolve()
        for index, attribute in enumerate(attributes):
            if not isinstance(attribute, dict):
                raise ValueError(f"Gerber Job File FilesAttributes[{index}] must be an object: {item}")
            file_function = attribute.get("FileFunction")
            if not isinstance(file_function, str) or not file_function.strip():
                raise ValueError(f"Gerber Job File FilesAttributes[{index}] has no FileFunction: {item}")

            function_parts = [part.strip() for part in file_function.split(",")]
            is_profile = bool(function_parts and function_parts[0].casefold() == "profile")
            is_selected = file_function.strip().casefold() in requested
            if not (is_profile or is_selected):
                continue

            if is_selected:
                polarity = attribute.get("FilePolarity")
                if isinstance(polarity, str) and polarity.strip().casefold() != "positive":
                    raise ValueError(
                        f"Selected Gerber layer {file_function!r} has FilePolarity={polarity!r}; "
                        "UVtools FileArray does not map this job attribute to per-file InvertPolarity. "
                        "Select a positive-polarity layer or prepare a verified derived Gerber."
                    )

            raw_path = attribute.get("Path")
            if not isinstance(raw_path, str) or not raw_path.strip():
                raise ValueError(f"Gerber Job File FilesAttributes[{index}] has no Path: {item}")

            normalized = raw_path.replace("\\", "/")
            relative = Path(normalized)
            if (
                relative.is_absolute()
                or ".." in relative.parts
                or (len(normalized) >= 2 and normalized[1] == ":")
            ):
                raise ValueError(f"Gerber Job File path must be relative and stay inside its project: {raw_path}")

            resolved = (base_dir / relative).resolve()
            if not resolved.is_relative_to(base_dir):
                raise ValueError(f"Gerber Job File path escapes its project directory: {raw_path}")
            actual_function = gerber_file_function(resolved)
            if actual_function is not None and not job_file_function_matches_header(
                file_function, actual_function
            ):
                raise ValueError(
                    f"Gerber Job FileFunction {file_function!r} does not match "
                    f"the referenced Gerber X2 header {actual_function!r}: {resolved}"
                )
            if is_profile and not is_board_outline(resolved):
                raise ValueError(
                    f"Profile layer {raw_path!r} is not recognized as a UVtools board outline; "
                    "use an Edge_Cuts/Outline/Profile filename or .gko extension"
                )
            expanded.append(resolved)

    return expanded

def gerber_x2_attribute(path: Path, attribute: str) -> str | None:
    """Read one Gerber X2 TF attribute from the header, if present.

    Accepts both the X2 extended-command form (``%TF.FileFunction,...*%``) and the
    X1-compatible comment form the Gerber specification defines for the same
    attributes (``G04 #@! TF.FileFunction,...*``), which KiCad writes when its
    extended X2 option is off. Missing either form would silently skip the
    side and polarity guards below.
    """
    prefix = f"%TF.{attribute},"
    comment_prefix = f"G04 #@! TF.{attribute},"
    try:
        with path.open("r", encoding="ascii", errors="replace") as stream:
            for line in stream:
                line = line.strip()
                if line.startswith(prefix) and line.endswith("*%"):
                    return line[len(prefix):-2].strip()
                if line.startswith(comment_prefix) and line.endswith("*"):
                    return line[len(comment_prefix):-1].strip()
                if line.startswith("%ADD"):
                    break
    except OSError as exc:
        raise ValueError(f"Unable to inspect Gerber header: {path}: {exc}") from exc
    return None


def gerber_file_function(path: Path) -> str | None:
    """Read the Gerber X2 FileFunction attribute, when provided."""
    return gerber_x2_attribute(path, "FileFunction")


def job_file_function_matches_header(job_function: str, gerber_function: str) -> bool:
    """Compare job/RS-274X FileFunction labels, including KiCad Profile shorthand.

    Some KiCad job files declare "Profile" while the corresponding Gerber X2
    header declares "Profile,NP". This is the only accepted shorthand; copper
    layer and side labels must match exactly.
    """
    job_value = tuple(part.strip().casefold() for part in job_function.split(","))
    gerber_value = tuple(part.strip().casefold() for part in gerber_function.split(","))
    if job_value == gerber_value:
        return True
    return job_value == ("profile",) and gerber_value == ("profile", "np")


def gerber_file_polarity(path: Path) -> str | None:
    """Read Gerber X2 FilePolarity; UVtools FileArray does not map this attribute."""
    return gerber_x2_attribute(path, "FilePolarity")


def validate_inputs(seed: Path, gerber_files: list[Path], output: Path, anchor: str, *, job_file_functions: list[str] | None = None, merge_files: bool = False) -> tuple[Path, list[Path], Path]:
    seed = seed.expanduser().resolve()
    raw_files = [item.expanduser().resolve() for item in gerber_files]
    output = output.expanduser().resolve()
    if seed.suffix.lower() != ".goo" or not seed.is_file():
        raise ValueError(f"Seed must be an existing Mars 5 Ultra .goo file: {seed}")
    if not raw_files:
        raise ValueError("Provide at least one Gerber/Excellon artwork file or a non-empty .gbrjob manifest")

    # Expand the manifest before enforcing PCBExposure's image/drill extensions.
    # This keeps .gbrjob metadata out of the FileArray and validates every
    # resolved referenced path below.
    files = expand_gbrjob_inputs(raw_files, job_file_functions)
    if not files:
        raise ValueError("Gerber Job File did not resolve to any Gerber/Excellon inputs")
    files = [item.resolve() for item in files]
    if len(set(files)) != len(files):
        raise ValueError("Duplicate Gerber/Excellon inputs are not allowed")
    for item in files:
        if not item.is_file():
            raise ValueError(f"Gerber/Excellon input does not exist: {item}")
        if item.suffix.lower() not in VALID_EXTENSIONS:
            raise ValueError(f"Unsupported PCBExposure input extension: {item}")
    gerber_artwork = [
        item for item in files
        if item.suffix.lower() not in DRILL_EXTENSIONS and not is_board_outline(item)
    ]
    if not gerber_artwork:
        raise ValueError("At least one Gerber artwork file is required in addition to an outline")

    # One GOO output is one mask/process side. Do not superimpose top and
    # bottom artwork into a single raster, especially when MergeFiles is needed
    # to compose Excellon drill geometry.
    selected_side_tokens = {
        part.strip().casefold()
        for value in (job_file_functions or [])
        for part in value.split(",")
    }
    observed_sides = set()
    if "top" in selected_side_tokens:
        observed_sides.add("top")
    if "bot" in selected_side_tokens:
        observed_sides.add("bottom")
    for item in gerber_artwork:
        suffix = item.suffix.lower()
        if suffix in TOP_SIDE_EXTENSIONS:
            observed_sides.add("top")
        if suffix in BOTTOM_SIDE_EXTENSIONS:
            observed_sides.add("bottom")
        function = gerber_file_function(item)
        if function:
            function_parts = {part.strip().casefold() for part in function.split(",")}
            if "top" in function_parts:
                observed_sides.add("top")
            if "bot" in function_parts:
                observed_sides.add("bottom")
    if len(observed_sides) > 1:
        raise ValueError(
            "Top and bottom artwork must be generated in separate invocations and separate GOO files; "
            "a single output represents one board side."
        )
    for item in gerber_artwork:
        polarity = gerber_file_polarity(item)
        if polarity is not None and polarity.casefold() != "positive":
            raise ValueError(
                f"Gerber {item} declares TF.FilePolarity={polarity!r}; "
                "UVtools v7.2.1 does not map this X2 attribute to per-file InvertPolarity. "
                "Select positive-polarity artwork or prepare a verified derived Gerber."
            )
    has_drill = any(item.suffix.lower() in DRILL_EXTENSIONS for item in files)
    if has_drill and not merge_files:
        raise ValueError(
            "Excellon drill inputs require --merge-files: UVtools draws them as subtractive "
            "black geometry in the shared Gerber raster; as separate layers they are empty/skipped."
        )
    if anchor not in ANCHORS:
        raise ValueError(f"Unsupported anchor {anchor!r}; choose one of {', '.join(ANCHORS)}")
    if anchor not in ("None", "MiddleCenter") and not any(is_board_outline(item) for item in files):
        raise ValueError(f"Anchor={anchor} requires a board outline (.gko or Edge_Cuts/Outline/Profile filename)")
    if output.suffix.lower() != ".goo":
        raise ValueError(f"Output must use a .goo extension: {output}")
    if output == seed:
        raise ValueError("Output path must differ from the seed; the source seed is kept immutable")
    if output.exists():
        raise FileExistsError(f"Output already exists; choose a new path: {output}")
    return seed, files, output

def build_command(executable: str, seed: Path, gerber_files: list[Path], output: Path, *,
                  anchor: str = "TopLeft", layer_height_mm: float | None = None,
                  exposure_time_s: float | None = None, offset_x_mm: float = 0.0,
                  offset_y_mm: float = 0.0, invert_color: bool = False,
                  mirror: bool = False, merge_files: bool = False,
                  enable_antialiasing: bool = False) -> list[str]:
    command = [executable, "run", str(seed), "PCBExposure"]
    for item in gerber_files:
        command.extend(["-p", f"FileArray={item}"])
    properties = [
        ("Anchor", anchor),
        ("OffsetX", f"{offset_x_mm:.12g}"),
        ("OffsetY", f"{offset_y_mm:.12g}"),
        ("FlipVertically", "true"),
    ]
    if layer_height_mm is not None:
        properties.append(("LayerHeight", f"{layer_height_mm:.12g}"))
    if exposure_time_s is not None:
        properties.append(("ExposureTime", f"{exposure_time_s:.12g}"))
    if invert_color:
        properties.append(("InvertColor", "true"))
    if mirror:
        properties.append(("Mirror", "true"))
    if merge_files:
        properties.append(("MergeFiles", "true"))
    if enable_antialiasing:
        properties.append(("EnableAntiAliasing", "true"))
    for name, value in properties:
        command.extend(["-p", f"{name}={value}"])
    command.extend(["-o", str(output)])
    return command


def find_uvtools(override: str | None, *, dry_run: bool) -> str:
    if override:
        return override
    for name in ("UVtoolsCmd", "uvtools"):
        found = shutil.which(name)
        if found:
            return found
    if dry_run:
        return "UVtoolsCmd"
    raise RuntimeError("UVtoolsCmd not found; install and verify the pinned UVtools v7.2.1 build")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a Mars 5 Ultra .goo file using UVtools PCBExposure")
    parser.add_argument("seed", type=Path, help="Validated Mars 5 Ultra .goo seed (never modified)")
    parser.add_argument(
        "gerber_files", type=Path, nargs="+",
        help="Gerber/Excellon inputs or one .gbrjob manifest; pass Excellon drill files separately",
    )
    parser.add_argument("-o", "--output", type=Path, required=True, help="New output .goo path; it must not exist")
    parser.add_argument("--uvtools-cmd", help="UVtoolsCmd executable path (defaults to PATH lookup)")
    parser.add_argument(
        "--job-file-function", action="append", default=[],
        help="Exact .gbrjob FileFunction to include (repeat as needed); profile files are added automatically",
    )
    parser.add_argument("--anchor", choices=ANCHORS, default="TopLeft")
    parser.add_argument("--layer-height-mm", type=float, help="Optional LayerHeight override; otherwise retain seed setting")
    parser.add_argument("--exposure-time-s", type=float, help="Optional ExposureTime override; otherwise retain seed setting")
    parser.add_argument("--offset-x-mm", type=float, default=0.0)
    parser.add_argument("--offset-y-mm", type=float, default=0.0)
    parser.add_argument("--invert-color", action="store_true", help="Set UVtools InvertColor; physical polarity remains unqualified")
    parser.add_argument("--mirror", action="store_true", help="Set UVtools Mirror; verify orientation independently")
    parser.add_argument("--merge-files", action="store_true", help="Required when supplying Excellon drill files; combines drills as subtractive geometry into the Gerber raster")
    parser.add_argument("--enable-antialiasing", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Print command without invoking UVtools")
    args = parser.parse_args()

    if not math.isfinite(args.offset_x_mm) or not math.isfinite(args.offset_y_mm):
        parser.error("Offsets must be finite")
    if args.layer_height_mm is not None and (not math.isfinite(args.layer_height_mm) or args.layer_height_mm <= 0):
        parser.error("Layer height must be finite and positive")
    if args.exposure_time_s is not None and (not math.isfinite(args.exposure_time_s) or args.exposure_time_s <= 0):
        parser.error("Exposure time must be finite and positive")
    try:
        seed, files, output = validate_inputs(
            args.seed, args.gerber_files, args.output, args.anchor,
            job_file_functions=args.job_file_function,
            merge_files=args.merge_files,
        )
        executable = find_uvtools(args.uvtools_cmd, dry_run=args.dry_run)
    except (ValueError, FileExistsError, RuntimeError) as exc:
        parser.error(str(exc))

    if any(item.suffix.lower() in DRILL_EXTENSIONS for item in files):
        print(
            "[INFO] Excellon drill is composed as black subtractive geometry in the merged Gerber raster. "
            "Verify hole placement and polarity in the generated image."
        )

    command = build_command(
        executable, seed, files, output, anchor=args.anchor,
        layer_height_mm=args.layer_height_mm, exposure_time_s=args.exposure_time_s,
        offset_x_mm=args.offset_x_mm, offset_y_mm=args.offset_y_mm,
        invert_color=args.invert_color, mirror=args.mirror,
        merge_files=args.merge_files, enable_antialiasing=args.enable_antialiasing,
    )
    if args.dry_run:
        print(shlex.join(command))
        print("[SAFE] Dry run only: no UVtools operation or printer connection.")
        return

    output.parent.mkdir(parents=True, exist_ok=True)
    print("[INFO] Running PCBExposure; the seed is read-only and output is a new file.")
    result = subprocess.run(command, check=False)
    if result.returncode != 0:
        parser.error(f"UVtoolsCmd exited with status {result.returncode}")
    if not output.is_file() or output.stat().st_size == 0:
        parser.error("UVtoolsCmd returned success but did not create a non-empty output file")
    print(f"[SAFE] Created {output}. No printer connection, upload, or print-start was attempted.")


if __name__ == "__main__":
    main()
