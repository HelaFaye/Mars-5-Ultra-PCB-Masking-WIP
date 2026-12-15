# AGENTS.md

These shared rules apply throughout this repository. More-specific nested AGENTS.md files may add or specialize rules for their subtree. Follow the repository's design, safety, build, and test documentation too.

## 1. Understand the actual repository state

- Read this file, README, relevant architecture/design docs, contribution/build/test instructions, and the source involved. Trace call paths, data flow, ownership, physical interfaces, and external contracts before editing.
- Inspect the active branch, tracking/upstream refs, recent commits, status, staged/unstaged diffs, untracked/generated files, remotes, and submodules. Do not assume the default branch is active.
- Preserve user/other contributors' work. Never reset, clean, force-checkout, force-push, or overwrite changes for convenience. Fetching is not permission to merge or rebase.
- Verify actual printer model/firmware, board revision, toolchain versions, source revisions, dependency pins, and runtime configuration. Treat old notes, names, summaries, and third-party claims as leads, not proof.
- The supplied refined ZIP is the source baseline imported for this project. The accompanying PDF is an older handoff and does not describe every file or behavior in the ZIP.

## 2. Make small, evidence-led changes

- Prefer the smallest fix for a demonstrated problem. Follow the existing architecture, interfaces, units, timing, tolerances, and compatibility constraints; avoid speculative abstractions and unrelated cleanup.
- Do not invent measurements, pinouts, resin behavior, optical properties, printer protocol semantics, Z positions, mechanical clearances, or performance results. Label measurements, derived values, estimates, assumptions, hypotheses, and plans distinctly.
- Before changing APIs, binary/file formats, printer commands, persistent settings, wiring, or mechanical load paths, identify consumers and compatibility/safety consequences.
- Add focused regression coverage for confirmed bugs. Keep unrelated refactors separate.
- Keep mechanical dimensions in millimetres in CAD and document units explicitly at conversion boundaries.
- Do not silently change exposure polarity, bottom-side mirroring, board datum, image origin, or printer start behavior. These are process-critical contracts and require tests.

## 3. Plans, progress, and handoffs

- For substantial work, read the existing plan, progress/status log, decisions, and handoff first. Continue the existing record; do not create competing documents.
- Update plans when scope, priority, dependencies, or sequence change. Update progress as evidence arrives. At the end of each substantial work turn, update the relevant progress and handoff.
- Record date, changes/rationale, exact files/commits, commands and CI run links, observed results, unresolved questions, and what remains unverified.
- A handoff must work without chat history: branch/ref and commit, worktree caveats, authoritative docs, verified facts, failed/blocked checks, artifacts/logs, risks, and ordered next steps.
- Do not create tracking docs for trivial edits. Keep README, roadmap/plan, progress, verification matrix, and handoff status consistent.

## 4. Verify the actual target

- Identify the exact target: Mars 5 Ultra hardware revision and firmware, LCD/vat configuration, ESP32-S3 board revision, stepper driver breakout and sense resistor, motor/pump/tubing, resin batch/product, host OS, toolchain, and configuration.
- Run narrow tests first, then broader affected build/integration checks. Inspect output and exit status.
- Compile every CAD export mode; verify non-empty geometry, intended body/component count, bounds, manifoldness, and clearances. A successful OpenSCAD render is not a physical fit test.
- Use the most accurate emulator for the actual target/peripherals. For ESP32-S3 firmware, use qemu_esp32 when the SoC/board/peripheral models cover the path. Preserve chip/board differences; a host build or one variant's model does not prove another.
- A host build, mock, simulator, emulator, static analysis, or CAD clearance check proves only what that method covers. Use physical hardware for electrical, UV/optical, thermal, hydraulic, mechanical, chemical, sensor, timing, and printer-protocol claims not faithfully modeled.
- Separate firmware compilation from bench validation; separate printer upload acknowledgement from actual queue acceptance, print start, physical exposure, Z motion, and completed process.
- Report exactly what passed, failed, was skipped, and remains unverified. Compilation alone does not prove runtime, fit, compatibility, safety, or performance.

## 5. Integrate CI into existing workflows

- Before adding a workflow, inspect .github/workflows, triggers, jobs, matrices, permissions, and reusable workflows.
- When an existing workflow has the right trigger and purpose, add the check as a step, job, matrix entry, or reusable-workflow call. Do not duplicate triggers or repeat setup/build/test work in a separate workflow.
- Add a separate workflow only for a genuinely distinct trigger, permission boundary, schedule, runtime/isolation need, or lifecycle that materially benefits from separation; document why.
- Add deterministic regression tests and CI for reproducible defects. Use fixtures and mocks for external services and physical hardware; routine CI must never discover, upload to, start, move, or otherwise control a live printer.
- CI should cover Python scripts/tests, OpenSCAD exports, and PlatformIO firmware compilation where dependencies are available. Keep printer hardware tests, resin/process characterization, and long qualification runs separate from fast regression gates.
- For non-x86 firmware tests, use an appropriate emulator or correctly configured runner when the relevant peripherals are modeled. Clearly label model limitations.
- Verify the workflow on the actual PR/branch head and inspect logs/artifacts. A workflow file or queued job is not a passing test.

## 6. Review upstream and dependencies regularly

Applies to copied/vendored code, CAD libraries, firmware libraries, image-processing tools, printer protocols, and material/process references.

- At least monthly while an integration is active, and before releases or major integration work, check authoritative upstream commits, supported branches, tags/releases, changelogs, compatibility notes, security advisories, and fixes for known local issues.
- When touching an upstream-derived component, compare the exact local pin/vendor revision with the relevant upstream version. Verify the real source repository and device/model scope.
- Record the date, upstream repository and exact refs/versions inspected, relevant changes, and whether adopted/deferred/rejected with reason. Use existing plan/progress/handoff docs; add a tracker only when useful.
- Do not blindly update to latest. Preserve local adaptations and provenance; review diffs and API/ABI or file-format changes; adopt focused, reversible updates. Explain intentional pins and unvalidated newer versions.
- After updates, run relevant upstream tests and this repository's integration/regression checks. Recheck licensing, attribution, and security.
- Do not assume that a protocol document for another Elegoo model applies to the Mars 5 Ultra. Confirm model-specific command envelopes, fields, response codes, status values, and firmware behavior before enabling writes or motion.
- When useful, contribute generally applicable fixes to upstream projects and record the issue/PR/commit and local backport.

## 7. Provenance, safety, terminal and Git discipline

- Retain provenance for technical claims: source/path/commit, datasheet/SDS revision and page, printer firmware/model, board revision, resin batch, tool version, setup, reproducible command, units, and uncertainty.
- Separate raw observations from interpretation. Preserve negative results and contradictions; resolve them or label them unresolved.
- Do not commit Wi-Fi credentials, tokens, printer identifiers from private networks, private user/device data, proprietary firmware, or unlicensed assets. Prefer synthetic fixtures and sanitized captures.
- Default physical and printer operations to read-only or simulation. Require explicit authorization for printer writes, print starts, Z motion, UV exposure, calibration, servo movement, high-current testing, or irreversible changes. Record the target, operation, safe state, and recovery path.
- Keep the factory printer recoverable. Prefer external fixtures and reversible attachments. Do not drill, cut, glue, or permanently modify the Mars 5 Ultra unless the owner explicitly authorizes that specific change.
- Never replace the factory carriage springs, leveling hardware, or load path based only on nominal CAD. Require measured post locations, load-path review, LCD/tramming checks, and a reversible test plan.
- Disable the flipper/servo path until its complete kinematic chain, mounting, grip retention, travel limits, collision envelope, Z-park sensing, and emergency stop are independently reviewed and bench-tested.
- Do not use a GPIO state or printer idle status as the sole safety interlock for hazardous motion. A printer's idle state does not prove physical Z height.
- Provide a physical, normally-closed emergency-stop strategy that removes actuator energy. Consider what happens to the PCB if vacuum power is lost.
- Keep the printer lid closed during UV exposure. Protect eyes and skin from 405 nm UV. Do not bypass factory shielding or lid interlocks.
- Do not publish or recommend a homemade hydrochloric-acid / hydrogen-peroxide etchant recipe. Use a commercial etchant with its SDS and manufacturer's instructions.
- Follow resin/solvent/etchant SDS requirements for PPE, eye protection, ventilation, skin contact, storage, spill response, and waste disposal. Keep resin and cleaning solvents away from printer electronics and optics.
- Do not prescribe resin pigment, cure, bake, solvent-strip, or etch conditions as qualified until supported by the exact manufacturer's instructions and sacrificial-coupon tests.
- Do not assume a series diode on the ESP32 5 V feed guarantees USB/VBUS isolation. Verify the exact board power path and design deliberate power muxing/isolation.
- Specify TMC2209 current using the exact breakout's sense-resistor value, motor rating, and thermal conditions. A generic Vref value is not sufficient.
- Prefer short sequential terminal commands with visible output. Avoid opaque command chains; verify command paths, capitalization, options, branch names, and tool versions. Do not use force-push or destructive Git operations to conceal/recreate state.
- Review the final diff, working tree, generated files, test results, and documentation consistency before reporting.

## 8. Keep AGENTS.md current as the project evolves

- Treat this file as living operational guidance, not a one-time policy snapshot. When work reveals a durable project-specific rule, corrected path/command, new build/test entry point, changed dependency, emulator limitation, hardware constraint, recurring failure, security boundary, or useful workflow preference, assess whether AGENTS.md should change.
- Update the narrowest applicable AGENTS.md in the same workstream/session once the change is verified. Put subtree-specific rules in a nested file; keep repository-wide rules here. Do not duplicate inherited rules.
- Keep instructions evidence-based and actionable. Prefer a concise rule and a pointer to an authoritative design/procedure document over copying long explanations or volatile status.
- Remove or revise obsolete, contradicted, overbroad, or disproven instructions when new evidence supersedes them. Check related docs and nested guidance for conflicts.
- Do not add one-off task notes, guesses, personal commentary, or temporary debugging steps. Record transient findings in progress/handoff documentation.
- Verify referenced files, commands, workflow names, branch names, and dependency versions against the current tree before recording them. Include AGENTS.md maintenance in the diff review and handoff for substantial work.

## Project-specific rules

### Project purpose and source baseline

- This is an experimental MSLA contact-lithography / PCB masking station around the Elegoo Mars 5 Ultra. The refined ZIP is the imported source baseline; the PDF is an older handoff and is not authoritative where the two disagree.
- Read `README.md`, `docs/PROGRESS_AND_HANDOFF.md`, `docs/REVIEW_AND_REFINEMENT_PLAN.md`, `docs/VERIFICATION_MATRIX.md`, and `docs/BOM_and_Wiring.md` before substantial changes.
- Maintain one canonical firmware source: `firmware/platformio/src/main.cpp`. The root `.ino` is a deprecation stub; `firmware/archive/resin_and_vac_webui_legacy.ino` is an unsafe historical snapshot and must never be built or flashed.
- The current canonical firmware baseline is deliberately network-free and non-actuating. Do not remove its compile-time actuator gate as part of ordinary feature work.

### Evidence labels

- **ASSUMPTION** — parameter or behavior not measured or verified.
- **DOCUMENTED** — supported by current manufacturer/protocol documentation; record revision/date and model scope.
- **STATIC-VERIFIED** — checked by source inspection, tests, CAD compilation, or static analysis.
- **SIMULATED** — evaluated in CAD, numerical analysis, or emulator; state limitations.
- **BENCH-VERIFIED** — tested on the actual external fixture/electronics, safely isolated from printer control.
- **PRINTER-VERIFIED** — tested on the actual Mars 5 Ultra with model/firmware/setup/method and preserved evidence.

Never promote a claim without new evidence. A generated STL is not a fit test. An upload acknowledgement is not print acceptance. A status bit is not a physical sensor.

### CAD and mechanical design

- Use explicit datums and coordinate frames. Identify whether coordinates are LCD-centred, vat-centred, carriage-centred, or fixture-local.
- The preliminary first-prototype topology is a board-datum cassette K that stays with the PCB and docks to a reversible adapter on the original removable build plate P; use a separate bench cradle, not a vat-mounted fixture. Keep the existing vat jig, direct-carriage platen, flipper and enclosure unqualified. Do not dimension or install the adapter until the actual factory plate is measured. Preserve the OEM quick-release, self-levelling interface, springs, carriage and vat tilt.
- Public build-plate references currently establish only the aluminum-alloy plate, self-levelling/quick-release description, and manual insertion into a separate connecting block secured by a handle. No dimensioned factory plate drawing/CAD was found in the targeted public search. The third-party Mercury X wash-station adapter STEP is not factory plate geometry; never use its bounding box or features to dimension adapter A.
- The parametric cassette file `cad/mars5_pcb_carrier_cassette.scad` is an unmeasured concept only. Its default 70 × 50 mm board and 1.6 mm thickness are illustrative; its three keyed shoe profiles have matching open-entry guideways, but no adjuster screw, captured-thread cartridge, positive axial retainer or travel stop is modeled. Its CAD export readiness must stay `PRELIMINARY-CONCEPT`. Keep the nominal clip-station/pusher-axis separation assertions and the guide roof/floor/contact-face overlap guards intact when changing those features. Treat all pusher clearances and section dimensions as assumptions or source-derived geometry checks, not strength/tolerance qualification. Do not use its STL outputs for fabrication or printer installation; there is no build-plate adapter model. Replace example dimensions only from a controlled PCB drawing and preserve an explicit non-fabrication status until the bench design is reviewed.
- The external bench support/catch tray `cad/mars5_pcb_bench_cradle.scad` is a gravity-supported, non-hinged concept only. It is independent of the printer, mirrors the cassette's example envelope, and must keep its `PRELIMINARY-CONCEPT` classification. The tray does not capture K, index it precisely, or invert it; lift K out, turn it manually on the bench, then reseat it. Do not infer chemical compatibility, spill containment qualification, hardware access or manufacturing readiness from its CAD.
- Reserve I for image/raster pixel coordinates and P exclusively for the physical build platform. Do not reuse coordinate-frame symbols across software and mechanical frames.
- ELEGOO's Mars 5 Ultra X-axis motor-status service guide documents an X-axis crank and limit switch, but does not dimension or establish the crank-to-vat linkage. Do not equate the crank rotation axis with the vat pivot; keep vat-pivot and vat-sweep inputs unknown until controlled OEM geometry or measured motion evidence establishes the relationship.
- Distributor parts catalogues identify Mars 5 Ultra as sales/model code TL4832 (Mars 5 is TL4830) and list replacement IDs such as VAT KIT 001492 and SCREEN KIT 001493. Treat these as procurement/model cross-references only: TL4832 is not a hardware revision, and a parts listing is not dimensional or tolerance evidence.
- Maintain cad/mars5_ultra_constraint_model.json as the evidence manifest for printer reference geometry. Leave unmeasured transforms and motion inputs null/UNSET; do not fill them with convenient origins. Run python scripts/validate_printer_constraints.py for manifest consistency; --check-fit-inputs is a fail-closed evidence preflight only, not a collision solver or fit result. Keep reference SCAD exports labelled REFERENCE-ONLY.
- All nominal printer/vat/carriage/hood dimensions are assumptions until measured on the actual machine with dated raw evidence. The initial handoff reports zero physical caliper fields confirmed.
- Compile all CAD export modes and check non-empty output, bounds, intended connected-component count and mesh integrity. The current validator does not establish watertightness, fit, printability or strength.
- Do not install rigid spring spacers or modify the factory carriage load path without measured post locations, load-path review, tramming checks and explicit approval.
- The flipper is exploratory and incomplete. Keep servo/flip operation disabled until the complete pivot, drive, grip, stops, sensors, guarding, collision envelope and E-stop pass bench qualification.
- Resolve the side enclosure's disconnected bodies into a documented, fastened assembly before treating it as a complete enclosure.

### Firmware and electrical controls

- The current PlatformIO target `esp32-s3-devkitc-1` is a provisional generic ESP32-S3 compile target, not a confirmed board profile for the exact SuperMini revision. It overrides the flash geometry to 4 MB (`board_upload.flash_size = 4MB`, `board_build.partitions = default.csv`) so the image boots on qemu_esp32's 4 MB `esp32s3-supermini` (ESP32-S3FH4R2) model. The 8 MB default aborted there at boot. PSRAM is not enabled. Confirm the physical module is a 4 MB part before flashing, and keep CI booting the `esp32s3-supermini` model.
- Keep the PlatformIO platform and libraries pinned (`espressif32 @ 9.0.0`, `AccelStepper @ 1.64.0`). Change a pin deliberately and record the reason and the resolved core/toolchain versions.
- Firmware drives the driver EN line safe only once `setup()` runs. Actuator lines need hardware pulls that hold them safe through reset, ROM and bootloader. The EN pull-up is specified in `docs/BOM_and_Wiring.md` section 3.1. Latch a safe output level with `gpio_set_level()` before `pinMode(OUTPUT)`: Arduino core 4.0.0 ignores `digitalWrite()` until `pinMode()` registers the pin, and the latch resets to 0. Keep the `firmware-qemu` check modelling the EN pull-up (`--en-pull up`, the default).
- Keep `MARS5_ENABLE_ACTUATORS=0`; the compile-time assertion is intentional. Do not enable pump, vacuum, servo, Wi-Fi, HTTP, or printer control in ordinary CI.
- Before any actuator implementation, identify the exact board and driver schematic, verify GPIO assignments and boot states, fuse and power rails, USB VBUS isolation, motor current/Rsense and thermal margin, and add a physical normally-closed E-stop that removes actuator power.
- The archived firmware has an open fallback AP and unauthenticated actuator routes. It is retained only as historical source and must not be flashed.
- Never use a GPIO status or printer state as the sole proof of physical Z position or UV exposure.

### Exposure generation and file formats

- Validate the complete LCD image dimensions, physical pixel scale, registration datum, X/Y offset, clipping, polarity and bottom-side mirroring with synthetic fixtures and measured coupons.
- Treat 18 µm pixel pitch as sampling geometry, not proof of PCB line/space capability.
- The KiCad converter's actual plot polarity and SVG background behavior require a known-good KiCad fixture; do not assume the .goo output is correct merely because the script exits successfully.
- The current scripts reject non-zero light-off delay because the former fixed-offset .goo mutation was not format-verified. Do not reintroduce binary offset writes.
- Pin and document the UVtools CLI version and verify output with a parser/round-trip fixture before claiming .goo compatibility.

### Printer protocol and network

- The current SDCP utility is a local-only .goo metadata preflight. Do not restore network access, printer discovery, upload, print-start, telemetry-triggered actuation or dual-side orchestration without exact Mars 5 Ultra model/firmware evidence and a separately reviewed safety design.
- Routine CI must not access a live printer or ESP32. Use mocks and captured sanitized protocol fixtures.
- Separate file upload from print start. Verify file hashes, transfer completion and supported postconditions independently before any future printer control.
- Keep printer and ESP32 services off untrusted networks; never commit network identifiers or credentials.

### Resin and PCB process

- Siraya Tech Blu Clear V2 is not presumed to be a qualified PCB etch resist. Record resin version/batch, pigment identity/concentration, temperature, film thickness, exposure dose, wash, cure, etch and strip data.
- Replace drop-count pigment instructions with mass or calibrated-volume concentration. Measure 405 nm transmission and characterize cure depth and adhesion.
- Do not use the handoff's high-temperature bake or acetone strip as qualified process steps without resin-maker confirmation and sacrificial-coupon evidence.
- Calibrate delivered dispense volume gravimetrically over repeated setpoints. A board-area × target-film-thickness calculation is only a geometric starting point.
- Use commercial etchant and its current SDS/manufacturer instructions. Do not add a homemade HCl / hydrogen-peroxide recipe to code or documentation.
- Record line width, isolation gap, edge undercut, adhesion, pinholes, etch resistance, residue and stripping outcome for each coupon; do not infer capability from pixel pitch or one reported pass.

### Required tests and handoff

- Run Python compileall and pytest for script changes; add deterministic tests for bounds, polarity, orientation, path handling and mocked protocol failure cases.
- Run `python scripts/validate_cad.py` for CAD changes; inspect component count/mesh properties separately when required.
- Run `pio run -d firmware/platformio` for firmware changes; this is compile evidence only. Use qemu_esp32 only where the model covers the tested SoC/peripheral behavior.
- Emulate firmware with `scripts/qemu_firmware_smoke.py`: `merge --metadata <pio project metadata --json-output> -o flash.bin`, then `run --qemu-esp32 <checkout> --flash flash.bin --workdir <dir>` with `QEMU_XTENSA`/`QEMU_BIOS` set. CI job `firmware-qemu` does this at the pinned `QEMU_ESP32_REF`. Stop QEMU with SIGTERM, not SIGKILL, or the logic-analyzer VCD is lost. Emulated pad levels are logical (a floating pin reads 0), and times are emulated, not wall-clock, unless calibrated with `-icount`. Results are SIMULATED evidence only.
- Keep UVtools conversion and physical resin tests outside CI until reproducible fixtures and safe isolation exist.
- Update progress, refinement plan and verification matrix with exact commands, logs, CI links, blockers, evidence level and next safe tasks.
