# Progress and Handoff

Review date: 2026-12-11  
Repository: HelaFaye/Mars-5-Ultra-PCB-Masking-WIP  
Branch: review/engineering-baseline  
Current reviewed head before this handoff refresh: 72c0bea31a5c53c14fd43109dc44a68afa349bd9  
Implementation / exposure-pipeline commit: 2b0ef8af34574d7f2fbece1af2612cf871276e4c  
OEM tilt-release documentation follow-up: 72c0bea31a5c53c14fd43109dc44a68afa349bd9  
Baseline archive: mars5_ultra_pcb_refined.zip  
Historical document: mars5_ultra_pcb_handoff.pdf

## Current status

The project remains **experimental / pre-alpha**. The source baseline has been imported and its unsafe paths disabled. The current engineering work has concentrated on establishing a coherent mechanical/optical coordinate contract and making the image conversion pipeline deterministic.

No printer command, print-start, motion, UV exposure, pump, vacuum, servo, or physical PCB-process operation was performed. No physical dimensions, fit, loads, board retention, resin process, or printer compatibility have been qualified.

The vat-mounted registration/dispense frame and direct-carriage vacuum platen remain separate design concepts. Their nominal origins are not shown to coincide, and no board-transfer interface has been designed. The mechanical/optical contract documents the coordinate frames, inferred stack, candidate 3-2-1 registration scheme, retention failure cases, and required metrology.

The Mars 5 Ultra has a **factory tilt-release mechanism**. ELEGOO documents the feature; an independent review describes the vat tilting during layer release. This supersedes the handoff's external left-hinged cradle as the default design direction. Characterize the OEM motion and swept envelope before considering any supplemental vat support. Available public sources do not establish dimensioned pivot kinematics, travel, force, or allowable external loads.

## Changes in this work session

### Exposure pipeline — commit 2b0ef8a

- Changed SVG rasterization to preserve alpha instead of forcing the renderer background to black.
- Composited transparent artwork onto an explicit white mask background; current software convention is white = LCD-on and black = LCD-off. This is not a claim about positive/negative resist chemistry or the correct physical mask polarity.
- Added explicit --board-width-mm and --board-height-mm requirements.
- Added exact raster-to-board dimension checking at the nominal 0.018 mm/pixel mapping. The converter rejects mismatched raster dimensions; it does not stretch or silently crop registered artwork.
- Added bounded LCD placement, nearest-pixel half-up coordinate rounding, explicit front-left offset convention, and optional X mirroring for bottom-side experiments.
- Kept --invert explicit. Both polarity and bottom-side orientation remain physical hypotheses until checked with a known-orientation sacrificial coupon.
- Added tests for transparency, foreground/background distinction, polarity inversion, X mirror, board origin/offset mapping, dimension mismatch, invalid values, and LCD bounds.
- Installed librsvg2-bin in the Python CI job so the actual renderer fixture executes rather than being skipped.
- Added docs/MECHANICAL_OPTICAL_INTERFACE.md and updated AGENTS, README, plan, matrix, and BOM to share the datum/stack contract.

### Mechanical priority correction — commit 72c0bea

- Recorded the OEM tilt-release feature and supporting manufacturer / independent review sources.
- Deferred a separate external vat cradle until OEM motion is characterized and shown insufficient.
- Added explicit warnings not to restrain, duplicate, or infer mechanical limits from marketing imagery.
- Kept the flipper as an incomplete, disabled concept.

### Existing baseline controls retained

- Canonical PlatformIO firmware remains network-free and non-actuating; MARS5_ENABLE_ACTUATORS=0 is a compile-time gate.
- The historical networked sketch remains archived only. It contains an open fallback AP and unauthenticated actuator routes; do not build or flash it.
- SDCP uploader remains a local-only metadata preflight. Discovery, upload, print start, and telemetry-driven actuation are not enabled.
- Fixed-offset binary .goo light-off-delay modification remains removed; non-zero light-off is rejected.
- Rigid carriage spring/lockout spacers remain unqualified and must not be installed.
- No custom vat hinge/cradle, flipper, or actuator was added.

## Automated validation

### Full successful run on implementation commit

[GitHub Actions run 17](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48789887603), commit 2b0ef8af34574d7f2fbece1af2612cf871276e4c:

| Job | Result | Evidence boundary |
|---|---|---|
| Python tests | PASS — **31 passed** | Deterministic tests; included an actual rsvg-convert transparent-SVG fixture after CI installed librsvg |
| OpenSCAD export validation | PASS — **15/15 modes** | OpenSCAD 2021.01; non-empty, structurally parsed STL exports only |
| ESP32-S3 PlatformIO compile | PASS | Compile only; provisional generic esp32-s3-devkitc-1 platform target, not board upload or bench qualification |

The test run does not validate UVtools conversion, native .goo parsing, mask polarity at the printer, mechanical fit, watertightness, board retention, peel force, or chemistry.

### Documentation follow-up run

[GitHub Actions run 18](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48790203599), commit 72c0bea31a5c53c14fd43109dc44a68afa349bd9, re-runs the same three CI jobs after the OEM tilt-release documentation correction. Python and OpenSCAD jobs passed. At the time this handoff was written, the PlatformIO job was still in progress; consult the run for its final result. This was a documentation-only follow-up to the already-tested implementation commit.

## Evidence and limitations

| Area | Current evidence | Not established |
|---|---|---|
| SVG alpha/mask conversion | STATIC-VERIFIED by 31-test CI run including librsvg | Actual KiCad plot configuration, selected resist polarity, physical mirror convention |
| LCD coordinate mapping | STATIC-VERIFIED by bounded mapping tests | LCD-to-vat physical registration or board-to-image fiducial error |
| Mechanical datums | DOCUMENTED design contract | Physical vat/LCD/carriage transforms, board-transfer topology, fixture fit |
| OEM tilt-release | DOCUMENTED feature and observed independent review description | Dimensioned pivot, travel, force, swept envelope, external load rating, PCB peel suitability |
| CAD | 15/15 configured export modes pass | Mesh manifoldness, assembly, printability, fit, strength, clearance |
| Firmware | PlatformIO compile passes | Exact board revision, upload, boot/pin electrical states, E-stop, actuators |
| Printer transport | Local-only preflight | Mars 5 Ultra SDCP protocol, upload, print-start, motion |
| Exposure file | Raster PNG can be generated by code path/tests | UVtools runtime, .goo validity, printer interpretation |
| Materials/process | Manufacturer material information is recorded in prior review | Thin-film cure, adhesion, etch resistance, stripping, yield |
| Vacuum/peel | Candidate components and failure analysis documented | Hold pressure, leak rate, pressure decay, board movement, peel forces and power-loss behavior |

No physical Mars 5 Ultra, ESP32-S3, pump, vacuum, resin, FEP, copper, etchant, fixture, or board was tested.

## Safety state

- Printer discovery/write/upload/start/motion: disabled; model-specific protocol is not qualified.
- Pump/vacuum/servo: disabled in canonical firmware; no qualified electrical power design or physical E-stop exists.
- Archived legacy firmware: unsafe; do not build or flash.
- Flipper: incomplete / unqualified; do not operate.
- Rigid spring replacement: unqualified; do not install.
- Vat-tilt integration: characterize OEM mechanism first; do not restrain or duplicate it.
- HCl / hydrogen-peroxide etch recipe: rejected; use a commercial etchant and its current SDS.
- Resin thermal bake, acetone strip, pigment and cure conditions: unqualified; follow the exact manufacturer's current instructions and characterize on sacrificial coupons.

## Next safe tasks

1. **OEM vat motion survey:** use approved, non-invasive observation/documentation to identify moving subassemblies, pivot location, travel direction, normal/release states, swept envelope, return behavior and clearance. Do not force, obstruct, modify, or command the mechanism through an unverified protocol.
2. **Physical metrology:** measure LCD active-area location, vat footprint/slots/rim/FEP plane, carriage posts/springs/heights, hood/cable clearances, and the transforms between LCD, vat, and carriage frames. Record raw values, instrument, uncertainty, date, operator and photographs.
3. **Choose fixture ownership:** decide whether the board carrier travels with the carriage through dispense/exposure/peel or remains in a separate measured fixture. Define the board's A/B/C 3-2-1 datums and transfer/retention strategy before mating CAD.
4. **Validate the optical contract:** create a known-good KiCad plot fixture with fiducials and board outline; pin/document the renderer and UVtools CLI; parse and round-trip a golden .goo fixture; inspect output dimensions and pixel polarity. Only then use a sacrificial coupon to establish the physical resist polarity and dose.
5. **Bench-qualify retention:** measure vacuum pressure, leak rate, board movement and retention through the OEM peel motion using representative coupons and an independent catch. Test loss of pump power, hose/cup leaks, sensor faults and E-stop behavior before enabling actuators.
6. **Process characterization:** use exact resin manufacturer guidance, controlled gravimetric dispense trials, measured film thickness, exposure-dose matrix, adhesion, commercial-etchant resistance and stripping tests.
7. **Only after subsystem qualification:** revisit printer synchronization, actuator state machines, double-sided automation, and any supplemental vat support.

## Pull request

Draft PR: https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/pull/1  
Keep the PR in draft until the remaining source review and evidence gaps are resolved. No merge or hardware qualification is implied by CI success.

## Handoff rule

At every subsequent session close, record the branch and exact commit, files changed, exact commands and CI links, evidence level achieved, unresolved risks, and next safe steps. Do not call a software result a physical qualification.
