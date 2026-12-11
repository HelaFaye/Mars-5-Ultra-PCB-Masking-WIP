# Progress and Handoff

Review date: 2026-12-11  
Working repository: `HelaFaye/Mars-5-Ultra-PCB-Masking-WIP`  
Working branch: `review/engineering-baseline`  
Implementation baseline: `mars5_ultra_pcb_refined.zip`  
Historical document: `mars5_ultra_pcb_handoff.pdf`

## Current status

The repository has been initialized with project-specific engineering rules based on the shared AGENTS.md structure used in OmniCortex. The supplied archive has been reviewed at source and CAD level.

The project is **experimental / pre-alpha**. No printer write or control action was performed. No physical fit, electrical, firmware-on-board, UV exposure, chemical, pump, vacuum or PCB process qualification was performed during this review.

## Verified source observations

- The original lid-tube grommet SCAD exports empty geometry because its offset operation erodes the thin L profile.
- The original lockout spacer module places four sleeves close together rather than at the nominal carriage post coordinates.
- The original flipper model renders, but the fork and yoke are disconnected and there is no complete constrained pivot / grip mechanism.
- The side enclosure render contains multiple disconnected bodies whose assembly intent is not fully specified.
- The PlatformIO firmware contains a placeholder HTML document while the handoff describes a functional web interface.
- The fallback ESP32 access point is open and actuator HTTP routes are not authenticated.
- The host uploader contains print-start, status and dual-side assumptions that have not been established for Mars 5 Ultra firmware.
- The `.goo` light-off modification writes to a fixed binary offset without an included parser or format fixture.
- The original BOM calls the nominal values “Verified Caliper Dimensions”, while the supplied progress report states that zero fields were physically confirmed. Treat the dimensions as assumptions.

## Checks run

- Python syntax compilation: PASS.
- OpenSCAD export compilation: jig, platen, side enclosure, pump and flipper compile; grommet fails with an empty object.
- PlatformIO: not run; executable unavailable in review environment.
- UVtools: not run; executable unavailable in review environment.
- Physical Mars 5 Ultra / ESP32-S3 tests: not run.

See `docs/VERIFICATION_MATRIX.md` for exact evidence boundaries.

## Safety state

- Printer SDCP print-start/motion control: unqualified; do not use.
- Dual-side flipper / servo: unqualified; keep disabled.
- Network pump/vacuum controls: unsafe defaults; do not expose on an untrusted network.
- Rigid carriage spring replacement: unqualified; do not install.
- HCl / hydrogen-peroxide etch recipe: rejected; use a commercial etchant and SDS.
- Resin thermal bake / acetone strip: unqualified; require manufacturer confirmation and sacrificial-coupon evidence.

## Next safe tasks

1. Import the archive source files into the repository and add a reproducible CI baseline.
2. Repair the grommet geometry and lockout spacer coordinate logic, then add CAD regression checks.
3. Add Python unit tests for coupon geometry and mocked upload behavior.
4. Disable unqualified print-start and flipper paths pending model-specific protocol and mechanical reviews.
5. Reconcile the firmware web UI, route validation, network security and local physical controls.
6. Replace the “verified” BOM heading with measured/assumed evidence labels and complete the missing physical measurement record.

## Handoff rule

At every subsequent session close, record the current branch and exact commit, files changed, exact commands and CI links, evidence level achieved, remaining blockers, and next safe task. Never use “verified” without naming the method and preserving its output.
