# AGENTS.md — Mars 5 Ultra PCB Masking Station

## Purpose

This repository develops an experimental, reversible PCB masking and contact-lithography workflow around the Elegoo Mars 5 Ultra. The intended system combines:

- a registered PCB / exposure-mask fixture;
- controlled dispensing of UV-curable resist;
- LCD exposure using calibrated image files;
- controlled separation and board handling;
- optional vacuum retention and, only after independent qualification, double-sided handling;
- ESP32-S3 control and a host-side file preparation / printer communication workflow.

Treat this as an engineering project with coupled mechanical, optical, chemical, electrical, firmware, and printer-protocol subsystems. Do not treat a CAD render, a successful compile, or a generated exposure file as proof that the complete machine is safe or functional.

## Required engineering mindset

1. **Read the existing implementation before changing it.** Inspect the relevant CAD, firmware, scripts, documentation, and tests. Preserve useful work; do not rewrite or replace a subsystem simply because a different approach is convenient.
2. **Verify claims against primary evidence.** Prefer measured hardware data, manufacturer documentation, source code, reproducible test output, and saved logs over handoff prose or remembered assumptions.
3. **Separate design intent from qualification.** A parameter in CAD is not a measurement. A simulation is not a fit test. A successful firmware build is not a bench test. A printer ACK is not proof that a print started or that the requested action completed.
4. **Make the smallest coherent change.** Include tests and documentation with each implementation change. Avoid speculative refactors that obscure the current engineering state.
5. **Keep the stock printer recoverable.** Prefer external fixtures and reversible attachments. Do not drill, cut, glue, or permanently modify the Mars 5 Ultra unless the owner explicitly authorizes that specific modification after reviewing the consequences.
6. **Preserve evidence and handoff quality.** Every meaningful session must leave the repository in a state that another engineer can resume without reconstructing decisions from chat history.

## Source-of-truth order

When sources conflict, use this order and record the conflict:

1. Current, directly observed target-hardware measurements and test evidence, with date, instrument, method, and raw results.
2. Current manufacturer documentation for the exact printer, resin, electronics, and software version.
3. Reproducible tests and source code from the current repository revision.
4. The refined project archive imported into this repository.
5. The supplied PDF handoff, which predates parts of the refined archive.
6. Progress summaries, generated notes, and informal statements.

The refined ZIP is the implementation baseline for this repository. The PDF is a historical handoff, not a complete or current source tree. Where the PDF and ZIP disagree, inspect the ZIP's actual source and document the discrepancy.

## Evidence labels

Use these labels consistently in documentation, test reports, and PRs:

- **ASSUMPTION** — a value or behavior chosen for design exploration; not measured or confirmed.
- **DOCUMENTED** — stated in a manufacturer document or protocol reference; include its revision/date and scope.
- **STATIC-VERIFIED** — checked by source inspection, parsing, unit tests, or static analysis.
- **SIMULATED** — evaluated in CAD, numerical analysis, or an emulator; list the model and its limitations.
- **BENCH-VERIFIED** — tested on the actual external fixture/electronics with the printer disconnected or otherwise safely isolated.
- **PRINTER-VERIFIED** — tested on the actual Mars 5 Ultra, with model, firmware, setup, method, and evidence recorded.

Never promote an item to a stronger evidence level without new evidence. In particular, the current nominal CAD dimensions are **ASSUMPTIONS** until caliper measurements are recorded. The supplied progress document reports zero physical caliper fields confirmed.

## Read-first order

At the start of each task:

1. `AGENTS.md`
2. `README.md`
3. `docs/PROGRESS_AND_HANDOFF.md`
4. `docs/REVIEW_AND_REFINEMENT_PLAN.md`
5. `docs/VERIFICATION_MATRIX.md`
6. `docs/BOM_and_Wiring.md`
7. The specific CAD, firmware, or script files being changed.
8. The relevant upstream manufacturer / protocol documentation.

Use the most specific and most recently verified documentation when summaries overlap. Update the progress and handoff documents when the implementation or evidence state changes.

## System boundaries and architecture

Keep these responsibilities distinct:

- **CAD:** printable fixtures and enclosures, with explicit datums, tolerances, material assumptions, and export modes.
- **Exposure generation:** KiCad artwork normalization, board registration, polarity, mirroring, panel bounds, pixel mapping, and conversion to the printer's native format.
- **Printer transport:** model-specific discovery, upload, status observation, and optional print start. Upload and print-start must remain separate operations.
- **ESP32 firmware:** pump, vacuum, sensors, local controls, and any future motion/servo functions. The firmware must fail safe and must not assume that network commands are trustworthy.
- **Process documentation:** resin handling, cleaning, UV cure, adhesion, etch, stripping, waste, PPE, and calibration.

Do not infer printer Z position from an idle/ready status bit. Do not treat an SDCP protocol description for another Elegoo model as proof of Mars 5 Ultra compatibility.

## Mandatory safety gates

### Printer and UV

- Never send a print-start, motion, lift, flip, or other state-changing printer command during static review or CI.
- Do not use the live Mars 5 Ultra as a test fixture for protocol experiments. Use captured responses, mocks, or a spare/non-production device first.
- Keep the printer lid closed during UV exposure. Do not bypass factory UV shielding or interlocks.
- Do not claim that software telemetry proves physical Z height, board retention, or completed separation.
- A printer command requires model/firmware-specific protocol evidence, explicit operator intent, bounded timeouts, and a verifiable postcondition.
- The SDCP uploader must not expose a default path that starts a print. Upload-only is the safe default.

### Mechanical and electrical

- Do not replace the factory carriage springs, level hardware, or load path based solely on nominal CAD. Any rigid spacer design requires measured post locations, load-path review, LCD/tramming checks, and a reversible test plan.
- Disable the flipper/servo path until its full kinematic chain, mounting, grip retention, travel limits, collision envelope, Z-park sensing, and emergency stop have been independently reviewed and bench-tested.
- Do not use a GPIO state as the only safety interlock for hazardous motion.
- Include a physical, normally-closed emergency-stop strategy that removes actuator energy. Consider the failure state of the vacuum-held PCB when power is removed.
- Check the exact ESP32-S3 board schematic and pinout before assigning pins. Avoid strapping pins unless boot behavior is explicitly designed and tested.
- Do not assume a series diode on the external 5 V feed guarantees USB/VBUS isolation. Verify the actual board power path and provide a deliberate power-mux or isolation design.
- Specify TMC2209 current limits using the exact driver's sense-resistor value, motor rating, thermal conditions, and supply; a generic Vref value is not sufficient.

### Resin, etchant, and waste

- Do not publish or recommend a homemade hydrochloric-acid / hydrogen-peroxide etchant recipe. Use a commercial etchant with its SDS and manufacturer instructions.
- Do not treat the printer vat, FEP, LCD, or printer enclosure as a chemical processing vessel. Keep resin and cleaning solvents contained and away from printer electronics and optics.
- Do not prescribe thermal bake, solvent strip, pigment, or post-cure settings as qualified until supported by the exact resin manufacturer's guidance and coupon testing.
- Follow the resin and solvent SDS, use suitable gloves/eye protection/ventilation, prevent skin contact, and segregate uncured resin and contaminated solvent for proper disposal.
- Protect eyes and skin from 405 nm UV. Do not expose an operator during open-lid testing.

## Engineering workflow

### Phase 0 — establish a trustworthy baseline

- Import and preserve the supplied refined archive without silently changing its contents.
- Record the original archive checksum, file inventory, and import commit.
- Record toolchain and dependency versions.
- Make all unverified dimensions and protocol assumptions explicit.
- Reproduce the current compile/render results before changing geometry or behavior.

### Phase 1 — static validation and risk reduction

- Fix deterministic source defects first (empty CAD exports, invalid parameter handling, missing checks, unsafe default states).
- Add tests for coordinate transforms, image bounds, line polarity/mirroring, parameter ranges, and uploader behavior using mocks.
- Compile every CAD export mode and confirm outputs are non-empty. Check intended disconnected-part counts and mesh validity where applicable.
- Compile firmware in CI, but keep hardware qualification separate.
- Keep printer control disabled until model-specific protocol behavior and safety postconditions are established.

### Phase 2 — subsystem bench qualification

- Verify power rails, USB isolation, actuator driver current, emergency stop, sensor polarity, and fault behavior with printer control disconnected.
- Calibrate dispense volume gravimetrically over repeated doses and multiple volumes.
- Characterize vacuum hold and release with representative PCB coupons.
- Measure the fixture against the actual printer and verify that it cannot contact the LCD, FEP, vat seal, camera, heater, hood, or Z-column.
- Test resist adhesion, exposure dose, resolution, development/cleaning, etch resistance, and stripping on sacrificial coupons.

### Phase 3 — printer integration

- Validate read-only discovery and status observation first.
- Verify upload integrity independently from print start.
- Use model-specific firmware/protocol captures; document request IDs, response codes, status transitions, timeouts, and recovery behavior.
- Require explicit physical checks before any printer state change.
- Begin with an unmodified, non-production test file and conservative settings.

### Phase 4 — process and system qualification

- Record repeatability, dimensional accuracy, minimum isolated line/space, yield, edge quality, board flatness, residue, peel force, and failure cases.
- Qualify front and back processes independently before attempting automation.
- Keep dual-sided flip automation disabled until all mechanical and interlock requirements pass.
- Publish a reproducible, evidence-backed SOP only after the process is repeatable.

## Required verification

Run the checks relevant to the change and report the exact commands and results:

- Python syntax/import checks and pytest.
- OpenSCAD compilation for every exported part / parameter mode.
- PlatformIO firmware build for the exact configured target.
- Static lint/type checks where configured.
- Mocked network/protocol tests; CI must never contact or control a physical printer.
- Image/conversion tests that validate the complete output dimensions, polarity, registration, mirroring, and checksums.
- Documentation consistency checks for pin maps, units, source versions, evidence labels, and safety statements.

A skipped test is not a pass. Missing tools, unavailable hardware, or network restrictions must be stated clearly. Do not describe a build as passing when it was not run.

## Change and branch discipline

- Use focused branches and commits with descriptive messages.
- Read the current branch and working-tree state before editing; do not discard user changes.
- Keep generated STLs, machine-specific captures, printer credentials, Wi-Fi passwords, and resin exposure outputs out of Git unless explicitly intended and sanitized.
- Never commit Wi-Fi credentials, API tokens, printer identifiers from private networks, or other secrets.
- Add source files, tests, and documentation in the same change when possible.
- Do not add speculative hardware support or undocumented pin assignments.
- Preserve compatibility only when it is tested; otherwise document the migration path.

## Documentation and handoff requirements

Maintain these files as the authoritative project record:

- `docs/PROGRESS_AND_HANDOFF.md` — current state, exact commit, completed work, tests actually run, blockers, and next actions.
- `docs/REVIEW_AND_REFINEMENT_PLAN.md` — prioritized engineering plan and subsystem decisions.
- `docs/VERIFICATION_MATRIX.md` — evidence level and status for each critical claim.
- `docs/BOM_and_Wiring.md` — parts, ratings, wiring, fusing, isolation, and board-specific caveats.

At the end of each work session, update progress with:

1. repository branch and commit;
2. files changed and why;
3. exact commands/tests run and their results;
4. evidence level achieved;
5. unresolved risks and decisions;
6. the next safe, concrete task.

Do not leave a status note that says “verified” without naming the verification method and preserving its output.
