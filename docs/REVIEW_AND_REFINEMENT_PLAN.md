# Engineering Review and Refinement Plan

Date: 2026-12-11  
Baseline: `mars5_ultra_pcb_refined.zip` and `mars5_ultra_pcb_handoff.pdf` supplied for review  
Current project status: experimental / pre-alpha

## Design intent

Use the Mars 5 Ultra's 405 nm monochrome LCD as an exposure source for a thin UV-curable PCB resist film. Register a copper-clad board against a repeatable datum, meter the resist volume, expose a calibrated mask, and separate the board from the FEP without disturbing the resist image. The dispenser and handling hardware should be external and reversible.

The intended system has six independently qualified subsystems:

1. mechanical registration and carriage interface;
2. resin dispensing and film formation;
3. optical mask generation and exposure;
4. board retention and FEP separation;
5. firmware and electrical controls;
6. printer file transfer and process orchestration.

Do not automate the full chain until each subsystem has passed its own bench and target-hardware gates.

## Baseline defects and risks

### P0 — stop unsafe or unsupported actions

1. **Printer command compatibility is unproven.** The uploader assumes SDCP discovery, upload, status and Cmd 128 semantics. The reviewed community protocol reference is specific to another Elegoo model; it is not proof of Mars 5 Ultra compatibility. Keep all print-start and motion actions disabled. Establish the exact Mars 5 Ultra command envelope, response codes, request correlation and status transitions from safe read-only captures first.
2. **Network actuator control is unsafe by default.** The firmware fallback AP is open, and pump/vacuum/servo endpoints have no authentication or physical arming gate. Do not expose these endpoints on a production network. Add authenticated access, isolated network configuration, local arm control, strict argument validation, timeouts and a physical normally-closed emergency-stop path before enabling remote operation.
3. **Flipper mechanism is not complete.** The yoke and fork are separate, with no complete bearing/pivot, torque-transfer linkage, constrained jaw actuation, verified grip force, travel feedback or validated mounting stack. Disable flipper firmware and treat the CAD as an exploratory concept only.
4. **Chemical etch recipe must be removed.** Do not publish a hydrogen-peroxide / hydrochloric-acid recipe. Specify a commercial etchant and its SDS / manufacturer's procedure.

### P1 — fix deterministic engineering defects

1. **Lid grommet exports empty geometry.** The source erodes a 7.6 mm-wide L-profile by an offset larger than its width. Rebuild its 2D profile from outer and inner rounded-square contours; compile every export mode and check for non-empty, watertight output.
2. **Lockout spacer pattern is wrong.** The four sleeves are placed on a 13.2 mm pitch near the origin rather than at the nominal ±55 × ±27 mm post pattern. Correct the CAD coordinates, but do not install the rigid sleeves until actual post spacing, length, preload, load path and LCD tramming are measured and approved.
3. **Side enclosure includes disconnected bodies.** Decide whether each disconnected body is a separately printed/fastened part or add a defined attachment interface. Do not label the STL as a one-piece enclosure until the assembly is explicit.
4. **Exposure-file conversion is fragile.** The converter invokes the legacy `uvtools` command against a directory and patches a binary `.goo` field at a fixed byte offset. Confirm the current UVtools CLI and file format; replace raw offset mutation with a versioned parser/writer or supported CLI option, then add round-trip fixtures.
5. **Calibration coupon needs bounds and content tests.** Validate 4/6/8 zones, offsets, all coupon feature bounds, target dimensions, polarity and mirroring. Reject out-of-range offsets before invoking UVtools.
6. **Firmware input and state validation is incomplete.** Validate finite/ranged pump calibration and dispense requests. Make buttons edge-triggered and debounced. Enforce mutual exclusion between dispensing, priming, vacuum and any future motion. Ensure E-stop handling stays responsive through every state.
7. **The WebUI in the PlatformIO source is a placeholder.** It currently does not implement the functionality described in the handoff. Either implement and test the actual UI or correct the documentation and remove the claims.

### P2 — qualify materials and process

1. Reconcile the Blu Clear V2 cleaning and post-cure process with current Siraya Tech guidance. The documented guidance is approximately 15 minutes at 395–405 nm and limits IPA/ethanol soaking; a shorter cure, high-temperature bake or acetone strip is not manufacturer-qualified for this thin-film application.
2. Replace “drops per 10 mL” pigment instructions with a reproducible mass or calibrated-volume concentration, exact ink product, and batch record. Measure 405 nm transmission and test cure depth/adhesion.
3. Calibrate delivered volume gravimetrically across multiple setpoints and repeated trials. Include line prime, suck-back, temperature, viscosity and tubing compliance.
4. Establish copper preparation without assuming abrasive sanding is benign. Measure copper condition/thickness and compare a controlled cleaning / micro-etch preparation.
5. Establish line/space, adhesion, undercut, residue and strip capability on sacrificial coupons. Pixel pitch is not process resolution.

### P3 — consider automation only after qualification

1. Characterize vacuum hold/release and board retention across representative board sizes and surface conditions.
2. Characterize the tilt-peel mechanics and ensure the PCB does not move or flex during separation.
3. Qualify front and back exposure workflows separately.
4. Only then design and validate a double-sided handling mechanism, with physical position sensing, verified grip, guarded motion, E-stop and recovery path.
5. Add closed-loop process reporting only when each signal corresponds to a validated physical measurement.

## Recommended implementation order

### Milestone A — repository and test foundation

- Preserve the supplied archive as the source baseline.
- Add CI for Python syntax/tests, OpenSCAD exports and PlatformIO compilation.
- Add mocked SDCP tests; no live printer access in CI.
- Record exact tool versions and add a clean development setup.

### Milestone B — CAD correctness

- Fix the empty grommet geometry.
- Correct lockout spacer coordinates and label their dimensions as unmeasured.
- Resolve disconnected enclosure elements and flipper assembly intent.
- Add a render matrix and mesh/component checks.

### Milestone C — process image pipeline

- Establish exact KiCad plot export settings and a known-good reference artwork.
- Test board extents, origin, scale, polarity, front/back mirroring and image sampling.
- Confirm the current UVtools CLI and native file format using a pinned version.
- Remove undocumented binary patching until its format and checksums are proven.

### Milestone D — firmware safety and pump calibration

- Implement safe network defaults and local-only actuator arming.
- Add input validation, debounce, state machine interlocks, E-stop and watchdog behavior.
- Build with PlatformIO in CI and use qemu_esp32 only for supported modeled peripherals.
- Bench test power, USB isolation, driver current, sensors, pump and vacuum with printer disconnected.

### Milestone E — chemistry and physical process

- Build a controlled exposure matrix on sacrificial FR4 coupons.
- Measure delivered film thickness/volume, post-cure, adhesion, etch resistance and stripping.
- Record raw photographs, microscope measurements, timestamps and batch identifiers.
- Publish only the validated recipe as an SOP.

### Milestone F — printer integration

- Begin with read-only protocol capture.
- Verify model-specific upload in isolation.
- Keep print start, Z motion and double-side orchestration disabled until explicit safety review and supervised verification.

## Acceptance criteria for a process release

A PCB process release requires repeatable results across multiple coupons and boards, with recorded:
- exposure settings and resin/ink batch;
- measured wet-film / dry-film behavior;
- line/space and isolation results;
- adhesion and edge undercut;
- etch and strip performance;
- residue and FEP condition;
- board dimensions and registration repeatability;
- failure modes and operator safety controls.

A single reported “PASS” is not a process release.
