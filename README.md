# Mars 5 Ultra PCB Masking Station

**Status: experimental pre-alpha; not mechanically, electrically, chemically, or printer-qualified.**

This repository develops a reversible PCB masking / contact-lithography station using the Elegoo Mars 5 Ultra's monochrome LCD as a programmable 405 nm exposure source. The design explores registered PCB fixtures, metered UV-resist dispensing, exposure-file generation, vacuum-assisted handling, and ESP32-S3 control.

The supplied refined archive is the implementation baseline. It is not a validated build package. Read [AGENTS.md](AGENTS.md) before making changes.

## Current state

- The original lid-tube grommet generated empty geometry; its profile has been repaired and both export modes now render non-empty STL locally.
- Lockout spacer positions are corrected to the nominal four-post coordinates. Their CAD export is now blocked by default and requires an explicit `-D spring_lockout=true` review override; that override does not authorize installation. All physical dimensions remain assumptions.
- The flipper is an incomplete mechanical concept; keep it disabled.
- The three-part peristaltic pump CAD is not a verified assembly. Its assumed tube squeeze, rotor/stator Z registration and bearing retention/shaft interfaces need an explicit assembly model and tubing datasheet review before printing or motor tests.
- The vat-rim jig and direct-carriage platen remain unqualified legacy concepts, not an assembled station. The preliminary direction is a board-datum cassette that stays with the PCB and docks through a future reversible adapter on the original removable build plate. A parametric cassette concept CAD file now exists with example-only board dimensions, 3-2-1 supports/stops, three top-edge clips, three open-entry keyed pusher guideways and three replaceable-shoe profiles (export mode 3); it is explicitly PRELIMINARY-CONCEPT / NOT FOR FABRICATION. Frame export mode 1 contains two B-axis and one C-axis guide passage, lateral keyways, widened face apertures and unthreaded coaxial adjuster-access placeholders. Body/keyway/aperture clearances and the derived rear-wall thickness are assumed example values. The slider body/key is offset 0.60 mm below board mid-thickness while the contact face stays centred, increasing the main body-channel roof to 0.85 mm; the centred contact-face aperture governs the minimum roof at 0.60 mm, with a 3.4 mm base-floor ligament. The 0.55 mm roof and 2.0 mm floor limits are geometry guards, not strength allowables. The shoes remain exploded in preview: there is no screw, insert, captured-thread cartridge, positive axial retainer, travel stop, selected contact material, force or board-edge keepout. Nominal clip stations remain guarded by OpenSCAD layout assertions; these are not tolerance or physical-clearance tests. No printer adapter, fit, or load capacity is modelled. The OEM tilt-release remains unmodified. Public ELEGOO product/manual sources describe the plate and handle/connecting-block coupling but do not provide mating dimensions or CAD; the user-supplied Mercury X wash-station STEP has been imported and its bounds/solid count match the listing; it remains accessory geometry, not factory geometry. A separate `cad/mars5_pcb_bench_cradle.scad` concept now provides a passive three-pad catch tray for dry, manual handling; it is not hinged, does not invert or lock the cassette, and has no qualified chemical liner or spill rating.
- Canonical firmware is a non-actuating, network-free compile baseline. The original firmware is archived and unsafe; do not build or flash it. Since 2026-12-15 CI also boots the compiled image in [qemu_esp32](https://github.com/HelaFaye/qemu_esp32) and checks that STEP/DIR/vacuum stay low and the driver EN stays high from power-on with the specified board EN pull-up modelled (SIMULATED evidence only; the pull-up is specified in `docs/BOM_and_Wiring.md` §3.1 but not yet built). The firmware uses a 4 MB SuperMini flash profile (generic `esp32-s3-devkitc-1` with 4 MB flash and partitions) and boots on qemu_esp32's 4 MB ESP32-S3FH4R2 SuperMini model. The physical board is still unconfirmed: check that its module is a 4 MB part before any hardware use.
- The SDCP utility is local-only metadata preflight. It does not contact, upload to, start, or monitor a printer.
- `scripts/kicad_to_mars5_goo.py` and `scripts/generate_native_cal_goo.py` now produce PNG reference rasters only; they do not claim to encode `.goo`. `scripts/gerber_to_mars5_goo.py` wraps the source-reviewed UVtools v7.2.1 `UVtoolsCmd run <seed> PCBExposure -p FileArray=...` path for Gerber/Excellon inputs. It expands one `.gbrjob` only after explicit `--job-file-function` selections, auto-includes the profile as a board-bounds reference, rejects unsupported negative-polarity X2 layers, and requires `--merge-files` when Excellon is supplied so drill holes are composed into the Gerber raster. UVtools treats the profile as a board-bounds reference, not an exposure slice. The wrapper has fixture/regression tests but no runtime-verified output exists until a valid Mars 5 Ultra seed is supplied. The manufacturer first-print guide references a `printing test` GOO file on the supplied USB as a candidate seed source.
- Automated tests and GitHub Actions cover Python checks, CAD export generation, and PlatformIO compilation; the exact SuperMini board and physical behavior remain unqualified.

See the [refinement plan](docs/REVIEW_AND_REFINEMENT_PLAN.md), [verification matrix](docs/VERIFICATION_MATRIX.md), and [progress/handoff](docs/PROGRESS_AND_HANDOFF.md).

## Repository layout

- `cad/` — vat registration jig, carriage platen, parametric PCB cassette and separate external bench-cradle concepts (NOT FOR FABRICATION), grommet, side enclosure, pump, exploratory flipper and non-fabrication Mars 5 Ultra constraint-reference model.
- `firmware/platformio/` — canonical ESP32-S3 non-actuating PlatformIO baseline.
- `firmware/archive/` — unsafe historical firmware snapshot; do not build or flash.
- `firmware/resin_and_vac_webui.ino` — deprecated Arduino entry point that directs builds to PlatformIO.
- `scripts/` — KiCad SVG/reference-raster preparation, calibration coupon PNG generation, native UVtools Gerber-to-GOO wrapper, local-only printer-file preflight, CAD validation, source-driven pump audit and printer constraint-manifest preflight.
- `docs/` — BOM, engineering plan, progress/handoff and evidence records.

## Safe development workflow

1. Inspect the current branch and working tree.
2. Read [AGENTS.md](AGENTS.md), [progress and handoff](docs/PROGRESS_AND_HANDOFF.md), and the [BOM and wiring notes](docs/BOM_and_Wiring.md).
3. Run local static checks before editing.
4. Use mocks/fixtures for printer-network tests; CI must never contact or control a live printer.
5. Keep printer-control, carriage motion, UV exposure, pump/vacuum actuation and double-sided automation disabled until the relevant model-specific and physical safety gates pass.

## Tooling

Python raster tests use Pillow and `rsvg-convert`. The source-derived peristaltic-pump axial-envelope hypothesis can be printed with `python scripts/audit_pump_geometry.py`; its result is not a qualified assembly. UVtools v7.2.1 has been source-reviewed for the native Gerber/Excellon `PCBExposure` operation and repeated `FileArray` CLI properties. The wrapper keeps the seed immutable, requires explicit `.gbrjob` layer selection, rejects negative X2 FilePolarity that the CLI does not map to per-file inversion, and forces drill composition through `MergeFiles` whenever Excellon inputs are present. UVtools treats recognized profile/outline files as bounds references and omits them from exposure layers. Runtime installation, a valid `.goo` seed, operation execution and round-trip validation remain outstanding. The two raster generators output PNG references only, not printer files. CAD validation uses OpenSCAD. Firmware compilation uses PlatformIO (`espressif32 @ 9.0.0`, pinned). Firmware emulation uses `scripts/qemu_firmware_smoke.py` (`merge`, then `run --qemu-esp32 <checkout>`) with qemu_esp32's patched QEMU. The current generic ESP32-S3 board setting is provisional and must be reconciled with the exact SuperMini board revision before hardware use.

Record exact tool versions and commands in CI and handoff notes. A tool being available in a developer environment is not evidence that the target hardware works.

## Important limits

- The Mars 5 Ultra's nominal 18 µm pixel pitch is image sampling geometry, not proven PCB line/space capability.
- Dimensions in the initial CAD and BOM are assumptions until measured on the actual printer and recorded with evidence.
- A successful STL render is not a fit test. A firmware build is not a bench test. An SDCP acknowledgement is not proof of print start or completion.
- Use a commercial etchant and its SDS. Do not use or document a homemade HCl / hydrogen-peroxide etchant recipe.
- Resin cure, bake, wash, pigment, etch-resistance, and stripping conditions require manufacturer review and sacrificial-coupon characterization.

## Project records

- [Preliminary fixture architecture](docs/PRELIMINARY_FIXTURE_ARCHITECTURE.md)
- [Mechanical and optical interface contract](docs/MECHANICAL_OPTICAL_INTERFACE.md)
- [Engineering refinement plan](docs/REVIEW_AND_REFINEMENT_PLAN.md) — priorities, rationale and implementation sequence
- [Verification matrix](docs/VERIFICATION_MATRIX.md) — CI/static evidence, qualification status and release gates
- [Progress and handoff](docs/PROGRESS_AND_HANDOFF.md) — dated work history and current continuation state
- [BOM and wiring](docs/BOM_and_Wiring.md)


## Prior-art source archive

Immutable, license-preserving source snapshots for Photonic Etcher and QwicktracePCB/QwickFab—including their PCB exposure/alignment code and Qwicktrace's original exposure-table design exports—are archived under [`references/prior-art/`](references/prior-art/README.md). See its file-by-file blob provenance index and reuse boundaries before adapting code.


### Native Gerber/Excellon preflight example

After obtaining and verifying a genuine Mars 5 Ultra `.goo` seed, a top-copper-only dry run using a KiCad Gerber Job File plus its separate Excellon drill file is:

```sh
python scripts/gerber_to_mars5_goo.py \
  /path/to/original-mars5-seed.goo \
  /path/to/board/board.gbrjob /path/to/board/board.drl \
  --job-file-function 'Copper,L1,Top' \
  --merge-files \
  --output /path/to/new-top-side.goo \
  --dry-run
```

This only prints the native UVtools command. It does not invoke UVtools or contact a printer. For a bottom-side mask, select that side's exact copper FileFunction in a separate invocation and keep the two sides as separate files for a deliberate manual-flip procedure. Never select top and bottom artwork together unless superimposing them is explicitly intended and coupon-verified.


## Printer constraint evidence

See [the Mars 5 Ultra constraint-evidence register](docs/PRINTER_CONSTRAINT_EVIDENCE.md) for manufacturer/service sources, public CAD search results, coordinate frames, metrology requirements and physical-fit acceptance boundaries.


## Constraint reference model

See the Mars 5 Ultra constraint-evidence register and mechanical interface contract. Run python scripts/validate_printer_constraints.py to check the manifest and missing fit inputs. The optional --check-fit-inputs mode exits 2 while measured transforms, factory geometry or motion data are missing. This is not a collision solver. The OpenSCAD external-envelope, LCD-outline and build-volume exports are independent local-coordinate markers classified REFERENCE-ONLY, not fabrication parts.
