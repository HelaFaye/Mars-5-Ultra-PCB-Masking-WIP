# Verification Matrix

**Updated:** 2026-12-15 (full audit; see the top entry of [Progress and Handoff](PROGRESS_AND_HANDOFF.md))  
**Repository:** `HelaFaye/Mars-5-Ultra-PCB-Masking-WIP`  
**Verification baseline:** `main` at `20abdb759e8bc66919c777bf7555097da16cffa2`, including the corrected document ownership and documentation-structure regression tests.  
**Exact-head CI:** [run 49013152888](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49013152888) completed successfully on that commit: Python **88 passed**, OpenSCAD export validation passed, and PlatformIO compile passed.

**2026-12-15 audit (branch `ccr-42773056-olmqr7`; hosted CI [run 49455621303](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49455621303) passed all four jobs on `a2edc38`, including `firmware-qemu`):** compileall pass, pytest **112 passed**, CAD/constraint outputs unchanged, canonical firmware **booted in qemu_esp32** (SIMULATED) with the safe-output contract holding, and an 8 MB-header / 4 MB-SuperMini boot abort found. Rows below marked 2026-12-15 reflect this.

This matrix reports what the repository and its automated checks actually establish. A passing test is limited to the tested source, fixture, CAD mesh or compile target; it does not qualify the complete physical machine or PCB process.

See [Engineering Review and Refinement Plan](REVIEW_AND_REFINEMENT_PLAN.md) for priorities and design rationale, and [Progress and Handoff](PROGRESS_AND_HANDOFF.md) for dated work history and current continuation.

## Status vocabulary

| Status | Meaning |
|---|---|
| **PASS — CI/static** | The named automated check completed successfully on the cited commit. It proves only the behavior covered by that check. |
| **PARTIAL** | Some source, fixture, CAD or compile evidence exists, but the subsystem acceptance criteria are incomplete. |
| **BLOCKED** | A required input, controlled drawing, seed file, hardware test, or safety decision is missing. |
| **NOT TESTABLE** | The present evidence is insufficient to calculate or physically verify the claimed property. |
| **NOT QUALIFIED** | The design or process must not be treated as released, safe to fabricate, or ready for printer installation. |

Evidence labels follow `AGENTS.md`: **ASSUMPTION**, **DOCUMENTED**, **STATIC-VERIFIED**, **SIMULATED**, **BENCH-VERIFIED**, and **PRINTER-VERIFIED**. CI status is recorded separately from those physical qualification levels.

## Current verification summary

| Verification item | CI / static result | Qualification state | Remaining gate |
|---|---|---|---|
| Python source and regression suite | **2026-12-15 local: 112 passed** (adds Gerber side/attribute guards, exact coupon widths, emulator-check logic). Earlier: **PASS** — `python -m compileall -q scripts tests` and `python -m pytest -q`; 88 tests passed on exact head `20abdb759e8bc66919c777bf7555097da16cffa2` in CI run [49013152888](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49013152888). | STATIC-VERIFIED for covered code and fixtures only. | Run the new documentation-structure tests on this commit; retain regression coverage for parsing, bounds, polarity/orientation, path containment, CAD validation, pump audit and disabled printer operations. |
| OpenSCAD exports and mesh diagnostics | **PASS** — `python scripts/validate_cad.py` compiles the configured export modes, checks non-empty output, bounds, connected-component counts, watertightness and triangle orientation where supported. | STATIC-VERIFIED for emitted meshes; no physical fit, strength, printability or tolerance evidence. | Resolve documented multi-body defects and measure interfaces before promoting any fixture. |
| Printer constraint manifest | **PASS** — `python scripts/validate_printer_constraints.py` validates manifest structure and reports source-linked service observations. | **PHYSICAL FIT STATUS: NOT TESTABLE.** The run reports **18 fit-input gaps**. Collision solving is not implemented. | Obtain measured datums, controlled OEM geometry, defined motion and dated measurement records. |
| Gerber / Excellon intake and command construction | **PASS — tests only** in `tests/test_gerber_to_mars5_goo.py`; the wrapper validates input paths, job-file selections, X2 FileFunction/polarity consistency and command construction. | STATIC-VERIFIED wrapper behavior; **UVtools runtime and GOO output are not verified**. | Obtain a provenance-bearing Mars 5 Ultra `.goo` seed; run the pinned/source-reviewed operation on a disposable copy; inspect output layers and prove parser round-trip. |
| Image/raster preparation | **PASS — tests only** in `tests/test_exposure_pipeline.py` and `tests/test_calibration_geometry.py`. SVG rasterization and reference-raster geometry are covered by fixtures. | Reference PNG generation only; this is not a native printer file or physical exposure result. | Validate a real board drawing, pixel-to-physical registration, polarity and bottom-side orientation on a controlled coupon. |
| Local printer-file preflight | **PASS — tests only** in `tests/test_sdcp_dryrun.py`. The current utility hashes and reports local file metadata. | Local-only; no network socket or printer command. It does not parse/validate the GOO file or demonstrate printer compatibility. | Keep discovery, upload, print-start, telemetry and dual-side control disabled until exact Mars 5 Ultra firmware/protocol evidence and independent safety review exist. |
| ESP32-S3 firmware | **PASS — PlatformIO compile** using `pio run -d firmware/platformio`; the selected board definition is `esp32-s3-devkitc-1` with a 4 MB SuperMini flash override since 2026-12-15 (`board_upload.flash_size = 4MB`, `default.csv`); before that it used the 8 MB DevKitC-1-N8 default. Platform pinned 2026-12-15 to `espressif32 @ 9.0.0` (Arduino core 4.0.0, IDF 6.1), the version CI had resolved unpinned. | Compile-only. The exact SuperMini revision, power path, GPIO behavior and peripherals are not hardware-qualified. `MARS5_ENABLE_ACTUATORS=0` is enforced. | Identify the exact board revision and schematic; review power isolation, fusing, driver sizing, normally-closed E-stop and fault response; then bench-test with printer control disconnected. |
| Driver EN pull-up and boot-time EN level (2026-12-15) | **PASS locally — SIMULATED** with the board pull-up modelled (`esp32s3.pin-link,pin=10,pull=up`, the smoke check's default): EN high at 0 ns and never low on `esp32s3-supermini`. The former firmware **failed** this check (EN driven low ~1 ms at boot, from pinMode-before-latch); fixed. Hosted CI result recorded in Progress and Handoff. | Resistor **specified, not built** (`docs/BOM_and_Wiring.md` §3.1; 10 kΩ DESIGN CHOICE). Emulation is logical only: no value, divider, V_IH, rise time or back-feed. | Breakout schematic and EN polarity from the exact datasheet revision; divider vs V_IH; VIO back-feed review; bench measurement of EN through power-on/reset with VM disconnected. |
| ESP32-S3 firmware in emulation, 4 MB SuperMini profile (2026-12-15) | **PASS locally — SIMULATED** on qemu_esp32 `f00974f` `esp32s3-supermini` (4 MB) and `esp32s3-devkitc`: all 10 smoke checks. **CI [run 49601025125](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49601025125) on `31c06f7`:** the registry-built 4 MB image passed all 10 checks on `esp32s3-supermini` (job `firmware-qemu`). | SIMULATED only, as below. PSRAM not enabled or tested. | Confirm the physical module is a 4 MB part; the other gates below are unchanged. |
| ESP32-S3 firmware in emulation, former 8 MB profile (2026-12-15) | **PASS — CI [run 49455621303](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49455621303) and locally — SIMULATED** on qemu_esp32 `28de0a4` (`esp32s3-devkitc`, 8 MB; CI pin moved to `f00974f` after qemu_esp32 PR #5 merged): banner over USB Serial/JTAG, no panic/reset, STEP/DIR/vacuum never high, EN held high (`scripts/qemu_firmware_smoke.py`; CI job `firmware-qemu`). **FAIL by design on `esp32s3-supermini` (4 MB):** the 8 MB-header image aborts in `spi_flash`. | SIMULATED only: logical pad levels; no driver breakout, pull resistors, supply, USB VBUS or wall-clock timing modelled. The reset-to-`setup()` interval leaves EN undriven in firmware. | Superseded by the 4 MB profile row above. Remaining: hardware pull on driver EN; bench-verify boot-time actuator line states with actuators unpowered. |
| Peristaltic pump geometry | **PARTIAL** — source-driven parameter/axial-envelope audit and unit tests exist. | Geometry hypothesis only; no complete interference-checked assembly, motor/shaft/bearing retention, tubing datasheet match, flow, dose repeatability or bench test. | Build a separate review assembly from measured component data; resolve positive axial retention and test with representative tubing before motor use. |
| Carrier cassette and replaceable pusher shoes | **PASS — CAD compile/topology checks** for concept exports. | `PRELIMINARY-CONCEPT` / **NOT FOR FABRICATION OR PRINTER INSTALLATION**. Example board envelope and clearances remain assumptions; pusher shoes have no selected adjuster, positive axial retainer or travel stop. | Use a controlled PCB drawing, measured contact/copper keepouts, selected fasteners/material and a reviewed force/deflection budget. |
| External bench cradle | **PASS — CAD compile/topology checks** for the separate passive tray. | `PRELIMINARY-CONCEPT` only. It is a gravity-supported dry-handling concept, not a hinge, indexed inversion mechanism, chemical liner or qualified spill tray. | Select material/containment only after process chemistry and handling requirements are established; bench-check the actual cassette/tray. |
| Factory printer / build-plate interface | No dimensioned OEM plate/coupling geometry or complete physical reference assembly is present in the repository evidence. | **BLOCKED.** No adapter A or measured printer-relative transforms. | Acquire controlled Mars 5 Ultra drawings/native CAD or perform documented non-destructive metrology; preserve quick-release, self-leveling, springs, carriage and vat tilt. |
| Flipper / vat motion | CAD is exploratory; service observations do not establish the complete kinematic chain or pivot/swept envelope. | **NOT QUALIFIED.** Keep servo/flip operation disabled. Do not infer the vat pivot from the X-axis crank axis. | Obtain OEM linkage geometry or measured motion, then complete pivot/drive/grip/stops/sensing/guarding/collision/E-stop review and isolated bench tests. |
| Side-station enclosure | CAD export contains multiple separate bodies with no verified fastening assembly. | **UNQUALIFIED ASSEMBLY.** A mesh export is not a joined enclosure. | Define and verify fasteners, locating features, load paths, access and clearances before treating it as an assembled enclosure. |
| Vacuum retention and board transfer | No measured hold pressure, leak rate, lift/peel force, check-valve/reservoir behavior or loss-of-power response is established. | **BLOCKED.** No board-retention or controlled transfer claim. | Add pressure sensing and a fail-safe retention/release design; characterize with representative coupons and a printer-disconnected fixture. |
| Resin / UV exposure / etch / strip process | No target-process coupon data or qualified process window is recorded. | **BLOCKED.** No resin compatibility, transmission, cure depth, adhesion, resolution, peel, etch-resistance or stripping qualification. | Follow the exact material SDS/manufacturer instructions; measure film/dose/transmission and characterize sacrificial coupons with recorded batches and repeatability. |
| End-to-end station operation | Routine CI deliberately does not discover, upload to, start, move or expose a live printer and does not actuate an ESP32. | **NOT TESTED / NOT QUALIFIED.** No physical integrated run has been performed. | Complete independent subsystem qualification first, then approve a bounded, reversible, operator-controlled integration test with a verified recovery path. |

## Detailed automated evidence

### Python and source-level checks

The CI Python job runs:

```sh
python -m compileall -q scripts tests
python -m pytest -q
python scripts/audit_pump_geometry.py
python scripts/validate_printer_constraints.py
```

The test suite is organized around:

- `tests/test_audit_pump_geometry.py` — source-derived pump parameter and axial-envelope checks;
- `tests/test_calibration_geometry.py` — calibration-coupon geometry and bounds;
- `tests/test_exposure_pipeline.py` — raster dimensions, mapping, alpha/polarity and orientation fixtures;
- `tests/test_gerber_to_mars5_goo.py` — Gerber/Excellon intake and UVtools command-construction constraints;
- `tests/test_printer_constraints.py` — manifest schema, transform evidence and fit-input fail-closed behavior;
- `tests/test_sdcp_dryrun.py` — local-only preflight and disabled live operations;
- `tests/test_validate_cad.py` — CAD export diagnostics and explicit unqualified states;
- `tests/test_documentation_structure.py` — expected H1 titles and presence of matrix status/evidence boundaries.

The manifest checker reports three source-linked service-topology observations, but those observations do not satisfy any physical transform, factory geometry or motion requirement. It reports seven unset transforms, seven missing geometry inputs and four unknown/undefined motion inputs: **18 total gaps**. The collision solver status is `NOT_IMPLEMENTED`.

### CAD export and topology evidence

The passing hosted CAD job on the merge commit reported, among other configured exports:

| Export | Observed mesh result | Interpretation |
|---|---|---|
| Cassette frame | 1,922 triangles; 1 watertight component | Mesh integrity only; preliminary concept. |
| Retention clips | 624 triangles; 3 watertight components | Three detached clip bodies, as designed for separate parts. |
| Pusher shoes | 744 triangles; 3 watertight components | Three detached shoe profiles; not a completed retained/adjustable mechanism. |
| Cassette assembly preview | 2,858 triangles; 4 mesh components | `PREVIEW-ONLY`; not a single-body export or assembly qualification. |
| Bench cradle | 460 triangles; 1 watertight component | Preliminary passive tray mesh, no physical fit or spill rating. |
| Bench cradle preview | 484 triangles; 1 mesh component | `PREVIEW-ONLY`. |
| Constraint reference markers | Independent local-coordinate exports | `REFERENCE-ONLY`; not a physically transformed printer assembly. |

Other CAD states intentionally remain visible rather than being hidden by a green CI result:

- The flipper yoke/plate export contains disconnected islands; the combined exploratory export remains disconnected and **NOT FOR FABRICATION**.
- The side-station enclosure export contains four separate bodies; the pump pod and two internal supports have no verified fastening method.
- The four rigid spring-lockout sleeves remain an explicit opt-in mode and are **NOT FOR INSTALLATION** because post locations, spring/load path and tramming compatibility are not measured.
- The validator's watertightness and orientation checks do not establish strength, fatigue, resin printability, chemical compatibility, tolerances or fit.

### Firmware compile boundary

The hosted PlatformIO job runs:

```sh
pio run -d firmware/platformio
```

The environment is named `esp32s3_supermini`, but its configured board is the generic `esp32-s3-devkitc-1`. The latest completed compile reported 22,864 bytes RAM (7.0% of 327,680 bytes) and 305,169 bytes flash (9.1% of 3,342,336 bytes). Those are build-size diagnostics only. No firmware was flashed and no GPIO, sensor, actuator, USB/VBUS, power or E-stop behavior was bench-tested.

## Release and qualification gates

The following gates must remain closed until the stated evidence exists:

1. **File-format gate:** obtain and hash a genuine Mars 5 Ultra GOO seed; execute UVtools `PCBExposure` on a disposable copy; inspect layer polarity/drill composition and reopen the generated file with a parser. A dry-run command string is not a generated GOO file.
2. **Board-registration gate:** obtain a controlled PCB drawing with outline, thickness, edge plating/copper keepouts, component envelope and flatness limits; prove pixel mapping and orientation with a registered coupon.
3. **Printer-interface gate:** acquire controlled factory plate/coupling, vat/FEP, LCD/support, carriage/Z and tilt-linkage geometry or measured datums; populate transforms with uncertainty and measurement records; implement and independently review interference/tolerance analysis.
4. **Mechanical gate:** complete fasteners/positive retention, board-edge contact and force limits, material/chemical compatibility, and isolated bench fit/strength testing for cassette, cradle, pump and enclosure as applicable.
5. **Electrical/control gate:** identify the exact ESP32-S3 board and driver breakouts; verify power isolation, fusing, GPIO boot states, thermal/current limits, physical E-stop and fault behavior on a disconnected bench fixture.
6. **Process gate:** characterize resist film, 405 nm transmission, cure/dose, adhesion, resolution, peel, etch resistance and stripping over repeated sacrificial coupons under current manufacturer/SDS controls.
7. **Printer integration gate:** only after the preceding subsystem gates, review exact Mars 5 Ultra firmware/protocol evidence, define operator authorization, bounded state transitions, physical postconditions and a recovery procedure. Keep printer actions out of routine CI.

**Current disposition:** software/CAD regression checks pass, but the physical constraint model reports **NOT TESTABLE**, the GOO runtime path is blocked on a valid seed, firmware evidence is compile-only, and no physical process or integrated station is qualified. Do not fabricate or install the cassette, cradle, flipper, spacers or other preliminary concepts.
