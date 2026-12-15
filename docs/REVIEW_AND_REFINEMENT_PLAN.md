# Engineering Review and Refinement Plan

Date: 2026-12-12  
Baseline: `mars5_ultra_pcb_refined.zip` and `mars5_ultra_pcb_handoff.pdf` supplied for review  
Current project status: experimental / pre-alpha

See [Progress and Handoff](PROGRESS_AND_HANDOFF.md) for the current continuation record and [Verification Matrix](VERIFICATION_MATRIX.md) for per-subsystem evidence and release gates.

## Audit priorities — 2026-12-15

From the full audit recorded in [Progress and Handoff](PROGRESS_AND_HANDOFF.md):

- **Done 2026-12-15 (P0 profile):** the firmware now uses a 4 MB SuperMini flash profile, proven on the qemu_esp32 `esp32s3-supermini` model. **Still P0 before any hardware flash:** confirm the physical module is a 4 MB part (e.g. ESP32-S3FH4R2). If it is not, select the matching profile and re-prove it in emulation.
- **P0 (electrical), in progress:** the EN pull-up is **specified** (`docs/BOM_and_Wiring.md` §3.1, 10 kΩ to the 3.3 V VIO rail, DESIGN CHOICE) and modelled in CI. Its emulation exposed and fixed a firmware boot glitch (EN driven low between `pinMode` and `digitalWrite`). Remaining: verify against the exact breakout schematic and datasheet, build it, bench-measure EN through power-on and reset with VM disconnected. Then specify pulls for the other actuator lines (STEP; vacuum MOSFET gate pulled to its off level) and check boot strapping states.
- **P1:** keep the `firmware-qemu` CI job green. Extend it before any actuator work (for example button inputs over QMP, still with no actuation). When actuator code is reviewed, fix the gated `millis()` wrap comparison.
- **Done 2026-12-15:** qemu_esp32 PR #5 (flash sizing, graceful stop) merged as `f00974f`; CI's `QEMU_ESP32_REF` now pins it.
- **Done 2026-12-15:** Gerber one-side guard covers Protel extensions and X1 attribute comments; calibration coupon features are exact-width; PlatformIO platform/library pinned; dead `uvtools_command()` removed.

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

## Mechanical / optical integration baseline

The vat-mounted registration frame and direct-carriage vacuum platen are separate fixture concepts, not a verified assembly. Their nominal origins are not proven coincident and no board-transfer datum is defined. Use [the Mechanical and Optical Interface Contract](MECHANICAL_OPTICAL_INTERFACE.md) for common coordinate and stack definitions. Do not create mating CAD until the vat-to-LCD and carriage-to-LCD transforms, board registration scheme, and transfer topology are measured and selected.

## Baseline defects and risks

### P0 — stop unsafe or unsupported actions

1. **Printer command compatibility is unproven.** The supplied uploader assumed SDCP discovery, upload, status and Cmd 128 semantics. The reviewed community protocol reference was specific to another Elegoo model and is not proof of Mars 5 Ultra compatibility. The repository uploader is now local-only and all printer operations fail closed. Establish the exact Mars 5 Ultra command envelope, response codes, request correlation and status transitions from safe read-only captures before developing a separate upload client. Keep print-start and motion disabled.
2. **Legacy network actuator control is unsafe.** The archived original sketch starts an open fallback AP and exposes unauthenticated pump/vacuum/servo endpoints. It is retained for provenance only; never build or flash it. The canonical PlatformIO source does not initialize Wi-Fi or a web server and hard-disables actuators at compile time. Do not add remote actuator control until authentication, network isolation, local arming, input validation, timeouts, physical E-stop and fault handling are designed and bench-tested.
3. **Flipper mechanism is not complete.** The yoke and fork remain separate with no complete bearing/pivot, torque-transfer linkage, constrained jaw actuation, verified grip force, travel feedback or validated mounting stack. Treat the CAD as an exploratory concept only.
4. **Chemical etch recipe must be removed.** Do not publish a hydrogen-peroxide / hydrochloric-acid recipe. Specify a commercial etchant and its SDS / manufacturer's procedure.
5. **Do not duplicate the factory vat-tilt mechanism.** ELEGOO documents tilt-release on the Mars 5 Ultra; an independent review describes the vat tilting after each layer. The handoff's separate left-hinged external cradle is not the default design direction. Characterize the OEM motion, pivot, swept envelope, attachments and load path first. The available sources do not provide dimensioned kinematics. Keep printer control disabled; only consider a supplemental cradle if OEM motion cannot satisfy the PCB process and the supplemental structure preserves factory movement.

### P1 — correct deterministic engineering defects

1. **Lid grommet geometry repaired.** The original offset collapsed the thin L profile. The revised rounded-square difference produces non-empty output in both export modes under local OpenSCAD 2021.01. Physical acrylic fit remains unverified.
2. **Lockout spacer export safety-gated.** The four sleeves sit at nominal ±55 × ±27 mm post coordinates, but `spring_lockout` was previously unused and the generic fallback exported these spacers. The CAD now asserts unless `spring_lockout=true` is explicitly supplied and rejects unknown export modes. CI checks default rejection and explicit render. Dimensions remain assumptions; the rigid spring replacement must not be installed before measured load-path, spring, and tramming review.
3. **Side enclosure includes disconnected bodies.** Decide whether each body is separately printed/fastened or add an explicit attachment interface. Do not call the STL a complete one-piece assembly until the joining method is explicit.
4. **Exposure-file generation is not yet runtime-qualified.** The SVG and calibration scripts now generate PNG reference rasters only; they do not attempt unsupported PNG-directory conversion. The new `scripts/gerber_to_mars5_goo.py` constructs the source-reviewed native route `UVtoolsCmd run <Mars-5-Ultra-seed.goo> PCBExposure -p FileArray=<outline.gko> -p FileArray=<artwork.gbr> ... -o <output.goo>`. The repeated-property route is confirmed by UVtools v7.2.1 `RunCommand`, `ReflectionPropertyValue`, and `OperationPCBExposure.FileArray` source and by the maintainer's [UVtools issue #1127](https://github.com/sn4k3/UVtools/issues/1127). The wrapper has structural tests but remains **not runtime-verified**. Because `FileArray` creates `PCBExposureFile` entries with `InvertPolarity=false`, the wrapper rejects negative-polarity X2/job artwork and requires `MergeFiles=true` for Excellon, which is drawn as black subtractive geometry after the Gerbers. The generated drill overlay and effective resist-cure polarity still need inspection using a valid seed and sacrificial coupon. Obtain the manufacturer-supplied `printing test` `.goo` from the included USB, record its provenance and SHA-256, and use only a disposable copy for parser/round-trip and operation testing. The [ELEGOO first-print guide](https://wiki.elegoo.com/en/mars/startprinting) references the USB file but does not host the binary. Fixed-offset binary `.goo` mutation remains removed.
5. **Calibration coupon has geometry tests.** Tests cover 4/6/8 zones, image size, coupon bounds and invalid Y offsets. Verify all internal feature bounds and exposure polarity during a subsequent metrology pass.
6. **Firmware was reduced to a non-actuating baseline.** No Wi-Fi, web UI, pump, vacuum or servo actuation is enabled; a compile-time assertion prevents turning actuators on in this revision. A future controller requires exact board identification, physical E-stop, power isolation, driver sizing, fault states, watchdogs, debounce and a reviewable state machine.
7. **WebUI claims removed.** The PlatformIO implementation does not contain the promised functional WebUI. The legacy sketch is archived; do not describe a working network UI until it is actually implemented and qualified.
8. **SDCP client reduced to local preflight.** It prints file metadata and hash only. It does not parse the .goo format or contact a printer.
9. **Exposure stack and polarity require an explicit contract.** The inferred stack is LCD → vat window/FEP → metered resist film → copper face (toward FEP) → FR4 backing → carriage platen. This orientation is an assumption until checked on the actual assembly. Confirm exposure polarity with a simple registration coupon before using KiCad artwork.
10. **Vacuum retention is open-loop.** The design has no documented pressure sensor, check-valve/reservoir strategy, or defined power-loss response. Do not claim PCB retention during peel until hold pressure, leak rate, lift force, and fail-state behavior are measured.

### P2 — qualify materials and process

1. Reconcile Blu Clear V2 cleaning and post-cure process with current Siraya Tech guidance. The documented guidance is approximately 15 minutes at 395–405 nm and limits IPA/ethanol soaking; a shorter cure, high-temperature bake or acetone strip is not manufacturer-qualified for this thin-film application.
2. Replace “drops per 10 mL” pigment instructions with reproducible mass or calibrated-volume concentration, exact ink product, and batch record. Measure 405 nm transmission and test cure depth/adhesion.
3. Calibrate delivered volume gravimetrically across multiple setpoints and repeated trials. Include line prime, suck-back, temperature, viscosity and tubing compliance.
4. Establish copper preparation without assuming abrasive sanding is benign. Measure copper condition/thickness and compare controlled cleaning / micro-etch approaches.
5. Establish line/space, adhesion, undercut, residue and stripping capability on sacrificial coupons. Pixel pitch is not process resolution.

### P3 — consider automation only after qualification

1. Characterize vacuum hold/release and board retention across representative board sizes and surface conditions.
2. Characterize tilt-peel mechanics and ensure the PCB does not move or flex during separation.
3. Qualify front and back exposure workflows separately.
4. Only then design and validate double-sided handling, with physical position sensing, verified grip, guarded motion, E-stop and recovery path.
5. Add closed-loop process reporting only when each signal corresponds to a validated physical measurement.

## Recommended implementation order

### Milestone A — repository and test foundation

- [x] Import source baseline and add shared-format AGENTS.md.
- [x] Add engineering plan, progress/handoff, verification matrix and provisional BOM notes.
- [x] Add Python tests, OpenSCAD export validation, and CI workflow.
- [x] Confirm all three hosted CI jobs passed on the source-import commit.
- [ ] Pin/document exact PlatformIO platform/framework and exact target board once the SuperMini revision is confirmed.

### Milestone B — CAD correctness

- [x] Repair empty grommet geometry.
- [x] Correct nominal lockout spacer coordinates and gate their CAD export behind explicit opt-in; physical spring replacement remains unqualified and prohibited pending measured load-path/tramming review.
- [x] Compile every configured CAD export mode locally.
- [ ] Resolve enclosure assembly method and flipper kinematics.
- [ ] Select one board-support topology and define the datum/transfer interface between the vat-mounted frame and carriage platen.
- [ ] Inspect and characterize the Mars 5 Ultra OEM tilt-release motion and full swept envelope before designing additional vat hardware.
- [ ] Only consider a supplemental external cradle if the OEM mechanism is inadequate and the design preserves factory movement, load path, containment and recovery.
- [x] Add connected-component, per-component bounds, edge-manifold, winding and degenerate-facet validation; retain the flipper and enclosure as explicit KNOWN-ISSUE states.

### Milestone C — process image pipeline

- [x] Add bounds/range checks for image conversion.
- [x] Remove undocumented binary .goo mutation.
- [x] Add coupon geometry tests.
- [ ] Establish KiCad plot settings and known-good artwork.
- [ ] Runtime-verify `scripts/gerber_to_mars5_goo.py` against a validated Mars 5 Ultra seed using the native `UVtoolsCmd run <seed> PCBExposure -p FileArray=...` operation; inspect the merged Excellon drill overlay against known drill hits and qualify effective resist-cure polarity on a sacrificial coupon. The SVG and calibration scripts emit PNG reference rasters only, not `.goo` files.
- [ ] Pin UVtools and renderer versions; obtain or generate a Mars 5 Ultra-compatible native GOO seed; parse/round-trip a golden .goo fixture.
- [x] Define the software coordinate convention, alpha-correct SVG mask rasterization, and board-bounded LCD placement tests.
- [ ] Verify board datum, physical exposure-stack orientation, polarity, mirroring and exposure on a sacrificial coupon.
- [x] Add a synthetic transparent-SVG fixture for foreground/background contrast.
- [ ] Add a known-good KiCad plot fixture and UVtools .goo parse/round-trip fixture; validate polarity physically.

### Milestone D — firmware and electronics

- [x] Disable network and all actuators in canonical firmware baseline.
- [x] Archive unsafe legacy sketch and ensure it is not the PlatformIO entry point.
- [ ] Identify exact SuperMini board revision and validate GPIO/USB/power topology.
- [ ] Design physical E-stop, fusing, isolation and driver current limits.
- [ ] Specify vacuum check valve/reservoir, pressure sensing, leak tests and power-loss response.
- [ ] After review, implement and bench-test a safe actuator state machine and pump calibration.
- [ ] Use qemu_esp32 only for modeled ESP32-S3 behavior; keep physical electrical tests separate.

### Milestone E — chemistry and physical process

- [ ] Build controlled exposure matrix on sacrificial FR4 coupons.
- [ ] Measure delivered film thickness/volume, post-cure, adhesion, etch resistance and stripping.
- [ ] Record raw photographs, microscope measurements, timestamps and batch identifiers.
- [ ] Publish only a validated recipe as an SOP.

### Milestone F — printer integration

- [x] Make current uploader local-only and fail closed.
- [ ] Begin with read-only model-specific protocol capture.
- [ ] Verify model-specific upload independently of print start.
- [ ] Keep print start, Z motion and double-side orchestration disabled until explicit safety review and supervised verification.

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


## Prior-art reuse direction — 2026-12-11

The project should reuse proven software/process ideas while keeping its Mars 5 Ultra-specific interfaces and validation boundary:

1. **Gerber ingest/render:** evaluate Photonic Etcher (`Andrew-Dickinson/photonic-etcher`, MIT, inspected commit `7e304390eb01825aa3515fc29dbf1e6228529e01`) for `pcb-stackup`, Gerber classification, per-layer SVG, previews, drill subtraction, inversion, and anchor/offset UI. Its existing output serializers target Anycubic Photon formats, not Elegoo GOO; do not reuse its binary writer. Preserve the MIT notice if selected code is copied.
2. **Registration/alignment:** use Qwicktrace/QwickFab (`joelkoz/QwicktracePCB`, MIT, inspected commit `da129493096f6861ddb37b46a00a008400afb3a4`) as a reference for bounding-box/board coordinates, profiles, fiducial alignment, deskew and two-sided workpiece handling. Do not port its whole Electron/Raspberry Pi/CNC stack or rely on its hand-written Gerber transform code without independent parser/geometry validation.
3. **Exposure method:** use Haidekker's 2026 UGA articles as the closest procedural precedent for direct Gerber/pixel exposure and a vat-mounting-point frame; preserve the distinction that its tested target is a Halot-One Plus and conventional photoresist-coated copper, not this Mars 5 Ultra/Blu Clear V2 concept. Consider a manually flipped, three-layer double-side prototype before any powered flipper.
4. **File-format output:** keep the existing native UVtools `PCBExposure` wrapper and validate it with the pinned UVtools build. The UGA `.uvp` packaging is not proven compatible with UVtools v7.2.1's Generic ZIP manifest format. Do not add the Anycubic serializer or hand-edit GOO bytes.
5. **Process chemistry:** keep conventional photoresist-coated copper and liquid Blu Clear V2/resin-film experiments as separate process branches. UGA's developer/exposure outcomes cannot qualify the resin-film chemistry; each needs its own datasheet-backed and coupon-tested SOP.

Before adopting source code, check the exact dependency license graph, pin versions/commits, preserve notices, archive the selected source snapshot, add tests for the adapted behavior, and document any upstream changes.


### CAD selector contract

Every multi-part OpenSCAD source must enumerate each supported `export_part` value explicitly and fail with an assertion for all other values. Do not let a final `else` silently choose a default part. `scripts/validate_cad.py` checks the unsupported selector against every CAD source.


### Preserved upstream code/design snapshots — 2026-12-11

The project now archives 106 exact upstream files under `references/prior-art/`: Photonic Etcher (32 files) and QwicktracePCB (74 files). The archive includes both original MIT license texts, the full Photonic app source/dependency lock, Qwicktrace's relevant exposure/alignment modules, profiles, its original exposure-table Gerber/Excellon/KiCad design sources, and its nine exposure-table STL exports.

Reuse roadmap:
- First build a read-only Gerber fixture audit using Qwicktrace's archived example board outputs and a standards-aware parser; use Photonic Etcher's `pcb-stackup`/Tracespace architecture as the renderer reference.
- Keep Gerber parse/render outputs independent of any printer file format. Reuse the current UVtools native PCBExposure wrapper to generate Mars 5 Ultra GOO after its seed-based parser round-trip gate is cleared.
- Implement a Mars 5 Ultra-specific board/LCD coordinate transform as a project-owned tested contract, borrowing Qwicktrace's separation of PCB-mm, pixel and display frames. Test mirrored/asymmetric fiducials and dimensional unit conversions.
- Do not reuse Photonic's Anycubic-specific binary serialization, Qwicktrace's handwritten Gerber rewriting, or its CNC/GPIO/laser controller as production code.
- Preserve upstream MIT notices; evaluate dependencies independently. Keep UVtools as a CLI process boundary unless AGPL compliance is deliberately addressed.


### Archived Gerber/Excellon fixture integration — 2026-12-11

Use the archived QwicktracePCB Exposure-control project as a real external fixture for the native UVtools wrapper. Its X2 Gerbers cover both copper sides, both solder masks, both legends, paste layers and the board profile; the Excellon file is metric. Regression tests now ensure:
- all supported image/drill paths are accepted and forwarded individually through repeated `FileArray` properties;
- the `Edge_Cuts` file is identified as the board outline;
- seed bytes remain unchanged and output is not pre-created by the wrapper;
- the `.gbrjob` descriptor is not mistaken for a mask image.

Do not describe this as Gerber parser compatibility until UVtools is run against a validated Mars 5 Ultra seed and the resulting .goo is read back and visually inspected.


### STL topology and export contract

The CAD validator now checks STL bounds, watertight edge incidence, degenerate triangles and connected components in addition to non-empty export. A normal part must be one closed component. The exploratory flipper combined export is intentionally two separate components; the optional spring-lockout export is four independent spacers and remains fail-closed by default. These are static mesh checks only, not physical fit, printability or strength evidence.


### CAD multi-body issues confirmed by topology CI

Static OpenSCAD output shows:
- Side-station main-box export: 4 disconnected watertight components. Preserve as a multi-part assembly concept; define mechanical fasteners/retention rather than exporting it as though it were a single enclosure.
- Flipper yoke export: 2 disconnected mesh components. Combined yoke/fork export: 2 components, so the intended assembly/part boundaries are not demonstrated. Keep flipper disabled; redesign the yoke and its relationship to the fork before any physical use.
- These counts are now explicit CI expectations to prevent accidental topology changes, not acceptance criteria for assembly quality.


### Gerber Job File intake

The native UVtools wrapper accepts one `.gbrjob` manifest and expands its `FilesAttributes` into individual Gerber paths. The job descriptor is metadata, not a PCBExposure raster input. Paths must be project-relative and resolve inside the manifest's directory tree. Excellon drill inputs remain explicitly supplied separately when not listed by the job manifest. Regression tests cover the archived Qwicktrace project and malicious path forms.


### Gerber Job File layer selection

Never translate all `.gbrjob` entries directly into an exposure. Require explicit FileFunction selection (e.g. `Copper,L1,Top`), add the board profile as a non-exposure bounds input, exclude all unselected layers, and reject selected negative `FilePolarity` because UVtools CLI FileArray doesn't provide per-file polarity mapping. Do not treat FileFunction or FilePolarity metadata as proof that the resulting resist polarity is correct.


### Excellon drill merge and Gerber X2 polarity

- Require `--merge-files` whenever a drill file is supplied. UVtools v7.2.1 draws the default Excellon polarity black, after the white Gerber artwork, as subtractive geometry only in a shared merged matrix. A separate drill layer is blank/omitted.
- Reject negative `TF.FilePolarity` Gerbers because the current UVtools FileArray API leaves `PCBExposureFile.InvertPolarity=false` and the Gerber parser does not import this job-level metadata. Keep positive copper layers selectable; do not silently reinterpret negative solder-mask layers.
- Require at least one Gerber artwork file. Excellon alone is not a valid exposure mask.


### Follow-up from component-bound diagnostics — 2026-12-11

1. **Flipper yoke:** redesign from first principles before any actuator work. The current mode-1 yoke splits into a 32-triangle pivot/arm island at X=-10..6 mm and a 404-triangle carriage plate at X=45..65 mm. The 39 mm X gap has no connector. Do not add a guessed bridge; first define the measured pivot axis, servo mounting, loads, stop/retention features, carriage interface, and collision envelope. Keep all actuation disabled.
2. **Side enclosure:** resolve the external pod and two internal supports as a documented assembly. Current bounds show the pod face meeting the shell at X=0 and the support blocks sitting on the nominal floor plane Z=2.6 mm, but there are no verified fastening features or retention method. Decide between a fused single body and removable screw-fastened parts after confirming pump/driver dimensions and service needs.
3. Re-run per-component CAD diagnostics after any redesign. A single closed STL mesh is not automatically a printable/strong enclosure; assembly interfaces and physical test remain separate gates.


### Gerber Job manifest/header consistency

For every selected artwork or auto-included profile, compare the .gbrjob FilesAttributes FileFunction with the referenced Gerber X2 TF.FileFunction header when the latter exists. Reject mismatches rather than trusting a stale job manifest. Keep FilePolarity verification separate; neither the manifest nor Gerber header by itself qualifies the final exposure polarity.


Gerber Job FileFunction matching allows the known KiCad shorthand `Profile` in the job manifest to match `Profile,NP` in the Gerber X2 header. Copper layer/side labels remain exact and mismatches are rejected.


### UVtools PCBExposure output semantics

Keep these source-reviewed v7.2.1 contracts explicit:
- A recognized `.gko` / `Edge_Cuts` / `Outline` / `Profile` file is a board-bounds reference and is excluded from generated exposure layers. It supports anchor/bounds, it is not a PCB image layer.
- Top/Bottom artwork should normally be generated as separate output files for a controlled manual-flip workflow. Do not pass both sides together unless combining them into one mask is a deliberate, independently tested operation.
- Excellon drill holes are black subtractive geometry after Gerber artwork and therefore require `MergeFiles=true`. If separate, the drill-only layer is empty and skipped.
- The current wrapper refuses drill files without `--merge-files`, uses explicit `.gbrjob` FileFunction selection, rejects negative job/X2 FilePolarity, and checks FileFunction metadata against the real Gerber header.


### One board side per GOO output

Reject a conversion when selected or detected artwork includes both Top and Bot side metadata. Generate separate top-side and bottom-side GOO files for a manual-flip workflow. This is especially important when `MergeFiles=true` is required to compose Excellon drill subtraction, since MergeFiles creates one combined exposure raster.


### Peristaltic pump assembly gate

The current stator, rotor and cover are independent exports with no documented assembly transform. Derived from the current nominal CAD, the radial tube gap is 1.75 mm for 4 mm OD / 2 mm ID tubing; rotor-bearing centre Z is 6.0 mm while stator channel centre Z is 6.5 mm; and the rotor plate at Z=0–2.5 mm overlaps the nominal 3 mm stator base web in a naive same-origin stack outside the centre bore. Treat this as an unresolved assembly interface—not a validated interference or a reason to add an arbitrary offset. Before geometry changes, produce a separate assembly model that defines motor/shaft entry, rotor axial position, bearing retention, stator orientation, cover and tube routing. Verify the tubing product's dimensions/material and characterize occlusion/flow/torque on an isolated fixture before any dispensing claim.


## Peristaltic pump axial-envelope candidate — 2026-12-11

| Derived interface | Candidate result | Evidence state |
|---|---:|---|
| Stator/rotor orientation | Stator inverted; rotor Z=0.625 mm | HYPOTHESIS ONLY |
| Feasible rotor offset from axial inequalities | 0.15–1.10 mm | Source-driven arithmetic only |
| Rotor plate / cover clearance | 0.625 mm | Nominal axial separation |
| Bearing pin / stator web clearance | 0.475 mm | Nominal; tolerance not included |
| Bearing / tube-channel axial fit margin | 0.475 mm | Full channel span within bearing envelope; center offset 0.875 mm |
| Radial roller / stator clearance | 1.75 mm | Existing nominal CAD |
| Tube OD minus radial gap | 2.25 mm | Intended compression/occlusion magnitude unknown |
| Full 3D collisions, shaft fit, cover fasteners, tube path | NOT TESTED | Requires measured datasheets and 3D assembly review |
| Pump torque, flow, fatigue, fluid compatibility | NOT TESTED | Requires isolated physical test and safety review |


| Pump audit parameter traceability | REGRESSION TEST ADDED | Axial audit reads bearing-pin clearance and other key dimensions from named SCAD assignments, not duplicated Python literals |


| Pump concentric clearances / axial window | REGRESSION TEST ADDED | Reads hub/cover diameters from SCAD, reports 4.1 mm stator-bore clearance, 1.5 mm cover-aperture clearance, 12.5 mm potential arm capture overlap and 0.95 mm axial positioning window. Retention itself remains NOT QUALIFIED. |


| CI package installation | WORKFLOW HARDENED | Uses Ubuntu's own source list for `librsvg2-bin` and `openscad`; ignores optional third-party package feeds that may return 403. Does not skip tests or package install failures. |


| Candidate axial-stop constraint | STATIC AUDIT / CI REPORT | A cover stop at the open-face z=0 datum needs at least 0.15 mm standoff to keep rotor position inside the axial bearing/channel fit interval; actual locator/retention is NOT DESIGNED |


| Minimum cover-stop standoff | REGRESSION TEST ADDED | Confirms the source-derived 0.15 mm lower-bound requirement; still not a designed/qualified locator |


## Current hosted verification — 2026-12-12

Branch head 1fc4893b240c478895092671e11adc61d1b6971e:

| Workflow | Python | OpenSCAD | PlatformIO |
|---|---|---|---|
| Push [48919326937](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48919326937) | PASS — 65 | PASS — export/topology checks | PASS — 92.72 s |
| PR [48919330898](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48919330898) | PASS — 65 | PASS — export/topology checks | PASS — 91.23 s |

PlatformIO environment: esp32s3_supermini; board definition: esp32-s3-devkitc-1; compiler size report: 22,864 / 327,680 RAM bytes and 305,169 / 3,342,336 flash bytes. This is a generic compile only; exact SuperMini board revision and physical hardware remain unqualified.

The standalone pump report emitted by CI: rotor axial candidate approximately 0.15–1.10 mm, midpoint 0.625 mm, minimum cover-stop standoff approximately 0.15 mm, and explicit NOT QUALIFIED notice. It does not constitute full 3D assembly or mechanical retention validation.



## CAD readiness reporting — 2026-12-11

| Validator output | Meaning | Current examples |
|---|---|---|
| `PASS` | Structurally valid single-body STL only; not a fit, strength, printability, or installation qualification | Normal one-component exports |
| `KNOWN-ISSUE` | Expected mesh is watertight but a documented design/assembly defect remains | Flipper yoke/combined export; side-station main enclosure |
| `NOT-QUALIFIED` | Accepted multi-body export has no assembly or installation qualification; review notice is mandatory | Four independent spring-lockout sleeves, even with explicit CAD opt-in |

The validator rejects unexpected component counts, boundary edges, non-manifold edges, inconsistent shared-edge orientation, and degenerate triangles. A future multi-body export cannot silently receive `PASS`: absent a specific known-issue notice it is reported as `NOT-QUALIFIED`. These STL checks do not detect all possible defects (including self-intersection, dimensional tolerance stack-up, mechanical loading, or print process behavior).



## Hosted verification — CAD readiness reporting correction — 2026-12-11

Implementation commit `7ec67002ec74c603fb2ec397791f50cea1652d16`:

| Trigger | Python tests | OpenSCAD export/topology | PlatformIO |
|---|---:|---|---|
| Push [48920407015](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48920407015) | PASS — 66 | PASS — expected single-body and classified multi-body outputs | PASS — 95.24 s |
| PR [48920410897](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48920410897) | PASS — 66 | PASS — expected single-body and classified multi-body outputs | PASS — 98.87 s |

PlatformIO environment: `esp32s3_supermini`; board definition: `esp32-s3-devkitc-1`; RAM 22,864 / 327,680 bytes (7.0%); flash 305,169 / 3,342,336 bytes (9.1%). Compile only; exact SuperMini hardware remains unqualified.

OpenSCAD's explicit opt-in spring-lockout output is now `NOT-QUALIFIED` (four separate sleeves, not an installed assembly). The flipper yoke/combined export and main side-station enclosure remain `KNOWN-ISSUE`. This CI result validates static export/reporting gates only; it does not qualify physical fit, printability, strength, fastening or assembly.


## Constraint-grade Mars 5 Ultra evidence — 2026-12-11

| Constraint evidence | Source result | Current status |
|---|---|---|
| External printer envelope | ELEGOO: 260 × 268 × 451.5 mm | MANUFACTURER-DOCUMENTED; bounding box only |
| Nominal build volume | ELEGOO: 153.36 × 77.76 × 165 mm | MANUFACTURER-DOCUMENTED; not physical vat or plate dimensions |
| LCD resolution / nominal active area | 8520 × 4320; 18 µm; calculated 153.36 × 77.76 mm | MANUFACTURER-DOCUMENTED + DERIVED; alignment and optical plane unmeasured |
| Published Z-axis accuracy | ELEGOO lists 0.02 mm | MANUFACTURER-DOCUMENTED performance value; not a mechanical tolerance |
| Z-axis service relationships | Official spring procedure: damper, nut, limit switch, cantilever, slider and spring/sensor cable relationships | DOCUMENTED TOPOLOGY; no hole coordinates or final locating dimensions |
| OEM tilt motion | Manufacturer confirms tilt-release | FEATURE CONFIRMED; pivot and swept envelope NOT MEASURED |
| Whole-printer native CAD | Not located in targeted public search | SEARCH GAP; not proof that private CAD does not exist |
| Ventilation adapter STEP | Community adapter only; reported 50 × 50 mm fan, 65 × 65 mm housing pattern, 60 mm duct | THIRD-PARTY MODEL; accessory geometry only |
| Vat/plate/holder community STLs | Aftermarket accessories | THIRD-PARTY MODEL; no factory geometry authority |
| L↔V, L↔P, C↔L and C↔V transforms | Not published in retrieved sources | NOT MEASURED; mating CAD cannot pass |
| Tilt swept volume / external fixture loads | Not published in retrieved sources | NOT MEASURED; no cradle/flipper/attached-hose clearance approval |
| Carriage, spring and post mounting coordinates | Service procedure shows topology but no coordinates | NOT MEASURED; no platen/lockout fit approval |

Fit-check acceptance requires source-traceable dimensions, measured coordinate transforms, motion envelopes and worst-case clearance budgets including measurement uncertainty. A CAD export, STL watertightness or nominal printer envelope is not physical fit verification.


### Functional CAD parameter traceability — 2026-12-11

| Design | Source CAD values being checked | Required evidence status |
|---|---|---|
| Vat registration jig | 236 × 166.7 mm vat envelope; 212 mm slot pitch; Ø6.5 mm slot assumption | NOT MEASURED: actual vat outline/slot geometry and LCD-to-vat transform |
| Direct carriage platen | 110 × 54 mm four-post pattern; Ø3.4 mm holes; Ø9.5 mm spring seats; 12 mm lockout sleeves | NOT MEASURED: post coordinates, thread/fastener, spring seats, mounting plane and load path |
| Flipper | Inherits platen pattern and derives pivot/jaw coordinates from nominal PCB dimensions | NOT QUALIFIED: carriage fit, pivot, grip and full swept envelope |
| Side enclosure | 118 × 82 × 96 mm nominal box | NOT MEASURED: mounting/attachment, outside clearance, access, routing and airflow |

The CAD parameter values are source-derived but remain assumptions about the target printer. They are not promoted to measured or static-verified fit evidence.


## Constraint-reference scaffold — 2026-12-11

| Check | Implemented contract | Result boundary |
|---|---|---|
| Manifest schema / target identity | Requires exact ELEGOO Mars 5 Ultra target and millimetres | STATIC consistency only |
| LCD active-area arithmetic | Verifies pixel count × nominal pitch | DERIVED nominal raster area; not glass/active edge measurement |
| Frame/transform declaration | C/L/V/Z/P/B frames; unknown transforms remain null/UNSET | No printer-relative positions inferred |
| Future measured transform | Requires proper rigid 4×4 matrix, positive position uncertainty, angular uncertainty and in-repo measurement record | Input validation only |
| Geometry/motion prerequisites | Explicit factory geometry, vat sweep, Z travel, plate insertion and transfer topology gates | Currently BLOCKED |
| OpenSCAD reference exports | External envelope, LCD nominal outline, build-volume envelope | REFERENCE-ONLY local frames; not fabricated parts |
| Collision/tolerance analysis | Solver state explicitly NOT_IMPLEMENTED | NO FIT RESULT |

The default manifest audit belongs in Python CI. The check-fit-inputs mode must return exit code 2 while required measurements/geometry/motion evidence is missing. It must not be interpreted as collision analysis even when all inputs later become available.


The reference geometry uses three independent plotting frames: E (external manufacturer bounding box), L0 (nominal raster-derived LCD active-area outline) and BV (nominal build-volume envelope). They are explicitly distinct from physical chassis frame C and physical LCD frame L. No relative transform is implied.


### Manufacturer service-topology evidence — 2026-12-11

| Evidence added | Validation contract | Fit consequence |
|---|---|---|
| Original Mars 5 Ultra tank and release-film kit guide | Source-linked observation IDs, source-register integrity, explicit limitations | Manufacturer topology only; no vat dimensions, FEP height or mounting pattern |
| Build-plate quick-release, leveling, spring and lead-screw-nut service pages | Record functional sequence and service component relationships; retain temporary 10 mm nut setup as service-only | No connector mating geometry, carriage coordinates, thread data or spring-seat dimensions |
| X-axis crank and limit-switch service guide | Exact-model applicability and explicit `linkage_to_vat_tilt_status: UNVERIFIED` | Do not infer vat pivot, motion law, travel or swept volume |
| Service observation validator/tests | Every observation must have registered source IDs, an evidence class, observations and explicit limits | Service notes do not satisfy geometry, transform or motion gates |

The fit-input preflight remains blocked at 15 unresolved requirements. No transform, factory geometry input, motion input or collision-solver status was promoted by this source review.


### Distributor model-code / replacement-part references — 2026-12-11

| Reference | New evidence | Boundary |
|---|---|---|
| Electus Distribution and Jaycar NZ parts-support articles | Mars 5 Ultra TL4832 vs Mars 5 TL4830; VAT KIT 001492; SCREEN KIT 001493; BUILD PLATE KIT 001502; T-TYPE SCREW MOTOR 001489; X-axis switch wire 001662 | Distributor catalogue references, not controlled dimensions, tolerances, drawings or proof of a hardware revision |

Use these part codes to make the future manufacturer drawing request unambiguous. Do not infer cross-model mechanical interchangeability from the shared listing of a build-plate kit or PFA consumable.


## Final implementation CI — passive external bench cradle — 2026-12-11

Implementation head: `19d3e315337ba046c250ddd10ae677f7c540084a`  
Run: [48945301271](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48945301271)

| Job | Result | Boundary |
|---|---|---|
| Python | PASS — 84 tests | Manifest consistency; printer fit remains NOT TESTABLE with 18 missing inputs |
| OpenSCAD | PASS — OpenSCAD 2021.01 | Bench tray: 460 triangles / 1 watertight component; tray preview: 484 triangles / 1 mesh component, PREVIEW-ONLY; cassette frame, clips and shoes also pass |
| PlatformIO | PASS | Generic `esp32-s3-devkitc-1` compile only; no physical board qualification |

The tray export is classified `PRELIMINARY-CONCEPT`. Its mesh result does not prove contact, stability, chemical compatibility, spill containment, printability, material strength or suitability for process use. The preview is not a detailed cassette or a fit result.

## External bench cradle concept CAD — 2026-12-11

| Item | CAD/CI treatment | Evidence boundary |
|---|---|---|
| Catch tray and perimeter wall | `cad/mars5_pcb_bench_cradle.scad`, export mode 1; expected one connected body | PRELIMINARY-CONCEPT; envelope and all clearances are assumptions; no spill/chemical/material qualification |
| Three support pads | Integral raised seats on two left-rail and one near-rail cassette lands | Concept topology only; contact footprint and inverted-clip clearance mirrored from the example cassette |
| Manual orientation change | Remove K, invert it on the bench, and reseat on the same pads | No hinge, capture, positive indexing, clamp or assisted inversion |
| Assembly preview | `export_part=0` | PREVIEW-ONLY; transparent envelope placeholder, not detailed cassette geometry |

The external cradle remains a dry-handling/layout concept. It must not contact or mount to the printer, vat, build plate or carriage. No resin, solvent, liner or other chemical compatibility is claimed.

## Preliminary carrier architecture — 2026-12-11

Selected concept: a manually handled PCB-datum cassette K retained with the board from bench loading through exposure; a reversible adapter A docks K to the original removable factory build plate P; a separate bench cradle supports loading/dispensing and cassette inversion. The original vat, FEP, LCD, quick-release, self-levelling interface, factory springs and Z load path remain unmodified.

| Design item | Preliminary decision | Evidence / verification boundary |
|---|---|---|
| Board-to-cassette registration | 3 hard FR4-side Datum A supports, 2 Datum B edge contacts, 1 Datum C edge contact | Design topology only; exact PCB, thickness, edge plating and clamp keepout missing |
| Board retention | Low-force orthogonal preload plus positive removable edge-capture clips | Retention and flex not tested; no vacuum in first prototype |
| Cassette dock | 3-2-1 seat with positive mechanical latch and asymmetric key | Dock geometry and repeatability not measured |
| Printer interface | Reversible perimeter clamp adapter on the original removable build plate | Exact plate geometry, permissible load and deflection unknown; no installation authorized |
| Public factory build-plate geometry search | ELEGOO product listing + V2 manual confirm alloy, quick release, self-levelling and insertion into a separate connecting block; Marathon OS STEP result is a Mercury X wash-station adapter | No factory plate dimensions/CAD found; third-party adapter bounds are not P geometry; keep coupling/transform gates blocked |
| Replaceable lateral pusher shoes | Two B shoes and one C shoe now have matched open-entry body guides, lateral keyways and widened face apertures in frame export mode 1; shoe profiles remain export mode 3. Slider body/key is 0.60 mm below PCB mid-thickness; contact face remains centred. | The body-channel roof is 0.85 mm; the centred contact-face aperture governs the 0.60 mm minimum roof. The 3.4 mm floor web is guarded by 0.55 / 2.0 mm minima; all values are geometric checks, not structural allowables. No axial capture, screw, cartridge, travel, material, force or approved edge keepout selected. |
| Handling | External three-pad passive catch tray; lift K out, manually invert on the bench, and reseat on the same pads | PRELIMINARY-CONCEPT; no positive indexing/retention, liner/chemical compatibility, spill rating, hinge or process qualification |
| Initial process | One side, manual handling; manual unload/reload for opposite side | No flipper, pump, vacuum, printer connection, motion or exposure |
| Factory hardware | Preserve original build-plate quick release, self-levelling parts, springs, carriage and vat tilt | Existing factory load path must not be modified |

The new carrier frame K is represented in `cad/mars5_ultra_constraint_model.json`. Two additional transforms (`K_from_B`, `P_from_K`) and one carrier/dock geometry input are explicitly unset/missing. Fit-input gaps therefore increase from 15 to 18; no unknown has been filled to make the concept appear to fit.

The preliminary concept does not alter the legacy vat jig, direct-carriage platen, flipper or side enclosure. Those exports retain their previous readiness classifications. Detailed adapter geometry, tolerances, materials, loads and printer-relative clearances remain blocked pending the actual PCB and factory build-plate measurements.



## Parametric cassette concept CAD — 2026-12-11

| Item | Model/CI treatment | Evidence boundary |
|---|---|---|
| Cassette K perimeter frame | OpenSCAD export mode 1; expected one connected watertight component | PRELIMINARY-CONCEPT; no fit/strength or print qualification |
| Replaceable pusher shoe profiles and guideways | OpenSCAD frame export mode 1 includes three open-entry body channels, lateral keyways and widened face apertures; shoe export mode 3 contains three disconnected profiles | PRELIMINARY-CONCEPT; nominal guide clearances are assumptions; no axial retention or preload hardware |
| Clip-to-pusher station spacing | OpenSCAD assertions compare clip-body footprints with the B/C pusher axes | STATIC-VERIFIED nominal spacing only; does not check tolerances, actual PCB edge keepouts, clip strength or installed motion |
| Datum A support shelves | Three integrated underside shelves | Concept topology only; contact load distribution and board flatness untested |
| Datum B/C locator shoulders | Two left-edge B contacts and one near-edge C contact | Fixed-stop concept only |
| Lateral preload / adjuster reservation | Three open-entry guideways align the replaceable shoe profiles; each blind end has a coaxial unthreaded adjuster-access bore placeholder | No screw, insert, captured-thread cartridge, captive nut, axial retainer, hard stop, travel, torque, preload or force selected; shoes remain exploded in preview |
| Edge retention | Three independent top-edge clips; export mode 2; expected three disconnected bodies | PRELIMINARY-CONCEPT; placeholder holes, no selected screw/thread/nut or verified retention load |
| Board defaults | 70 × 50 × 1.6 mm | Example/illustrative only; not target PCB definition |
| Clearance/keepout defaults | 0.35 mm XY clearance; 5 mm edge keepout; 1.5 mm clip overlap | Assumptions only; replace with drawing-specific constraints |
| Printer adapter A | Not modelled | Factory plate geometry/load/deflection unknown; remains an explicit missing fit input |
| Assembly preview | `export_part=0` | Visualization only; includes a non-manufacturing board placeholder |

The CAD validator adds an explicit `PRELIMINARY-CONCEPT` status so a watertight STL from this file cannot be mistaken for a fabrication pass. CI checks topology and selector behavior only. The model is not a fit, tolerance, material, retention, or printability simulation.


## Final-head CI — pusher-shoe profile CAD and clip/pusher separation — 2026-12-11

Head: `15df1b7f8a854b2a93c6e63eebae168af38d6be5`  
Run: [48944515438](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48944515438)

| Job | Result | Boundary |
|---|---|---|
| Python | PASS — 83 tests | Manifest consistency; physical fit remains NOT TESTABLE with 18 input gaps |
| OpenSCAD | PASS | Frame: 1,574 triangles / 1 component; clips: 624 triangles / 3 components; shoes: 756 triangles / 3 components; preview: 2,522 triangles / 4 components, PREVIEW-ONLY |
| PlatformIO | PASS | Generic ESP32-S3 compile only; not physical board qualification |

The nominal clip/pusher layout assertions passed. They compare the clip footprint width against pusher-bore radius and prevent the previous default station overlap. No manufacturing tolerances, real fasteners, board outline, edge keepouts, material or mechanical fit are established. All cassette exports remain PRELIMINARY-CONCEPT and must not be fabricated or installed.

## Final-head CI — preliminary cassette and pusher-bore concept — 2026-12-11

Head: `4d3e6089e794e2a1c166076c4108f88b3ccadb5d`  
Run: [48942337450](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48942337450)

| Job | Result | Boundary |
|---|---|---|
| Python | PASS — 83 tests | Manifest consistency; fit preflight still reports 18 gaps |
| OpenSCAD | PASS | Cassette frame: 1,850 triangles / 1 component; clips: 624 triangles / 3 components; assembly preview compiled, 3,450 triangles; invalid selector rejected |
| PlatformIO | PASS | Generic ESP32-S3 compile only; no physical board qualification |

The frame and clip exports are reported `PRELIMINARY-CONCEPT`; the full preview is `PREVIEW-ONLY`. Watertightness and preview rendering are not fit, strength, retention, material, printability or installation qualification. No factory plate adapter or printer-relative geometry is included.


## Guided lateral pusher/contact-shoe interface — 2026-12-12

| Interface element | Current CAD representation | Evidence / boundary |
|---|---|---|
| B-edge shoes | Two keyed slider bodies and shallow broad faces, each aligned to an open-entry guideway in the right rail | 70 × 50 × 1.6 mm board and all shoe dimensions remain illustrative assumptions |
| C-edge shoe | One matching keyed slider body and face in the far rail, using the rotated local guide profile | Same assumption boundary; no selected board or contact band |
| Body guideway | Frame export mode 1 subtracts a rectangular open-entry slider passage through each rail, leaving a blind rear guide termination | 0.20 mm nominal running clearance is ASSUMPTION, not a tolerance stack or print-fit result |
| Anti-rotation keyway | Side rib on each shoe matches a lateral keyway in the guide passage | 0.15 mm nominal keyway clearance is ASSUMPTION |
| Contact-face window | A widened shallow aperture provides clearance around the longer face profile at the board edge | 0.20 mm nominal XY clearance and 0.05 mm vertical clearance are ASSUMPTION; no approved edge band or copper keepout has been supplied |
| Rear adjuster access | Coaxial unthreaded access passage through each blind guide-end wall | 3.2 mm is a placeholder only; the calculated 2.5 mm rear wall belongs to the illustrative parameter set and is not a selected insert envelope |
| Guide roof ligament | 0.85 mm body-channel roof; 0.60 mm governing roof at the centred contact-face aperture | STATIC-VERIFIED arithmetic only; 0.55 mm minimum is a geometry guard, not a strength/fatigue/printability/process qualification |
| Threaded cartridge / retention | Not modeled | No screw, insert, captured-thread cartridge, captive nut, positive axial retainer, travel stop, material, torque, preload or allowable edge force selected |
| Preview and export status | Frame mode 1, clip mode 2, shoe mode 3; shoes remain exploded in preview | All cassette exports remain PRELIMINARY-CONCEPT / NOT FOR FABRICATION OR PRINTER INSTALLATION |

The guideways add a geometric mating concept to the former detached shoe profiles, but they do not close the pusher mechanism. The open-entry path is intended to make shoes replaceable; a future hardware review must still decide how to retain and actuate each shoe without loading the PCB edge beyond a measured limit. Do not fabricate or install these parts from the current example values.


## Hosted CI — guided pusher interface baseline — 2026-12-12

Head: `743b1f4a134beb3476589b72148f2a9541e0f8ba`  
Run: [49003678018](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49003678018)

| Job | Result | Boundary |
|---|---|---|
| Python tests | PASS | compileall, pytest, source-derived pump audit and printer constraint-manifest check |
| OpenSCAD export validation | PASS | `scripts/validate_cad.py` completed for the configured concept/reference exports; topology is not fit, tolerance or strength qualification |
| ESP32-S3 PlatformIO compile | PASS | Generic `esp32-s3-devkitc-1` compile only; no exact board or hardware qualification |

The 18 physical-fit inputs remain incomplete. No factory build-plate adapter, printer transform, PCB-specific contact region or mechanical pusher hardware is qualified.


## Hosted CI — guided pusher interface and roof-ligament guard — 2026-12-12

Head: `b70d2d035945498a85eb632bb1720f11ea8cb042`  
Run: [49003966237](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49003966237) — all three jobs passed.

| Job | Result | Evidence boundary |
|---|---|---|
| Python | PASS — **86 tests** | Includes source compilation, new pusher-guide assertions/manifest checks, pump audit and printer constraint input completeness |
| OpenSCAD | PASS | Cassette frame: 1,806 triangles / 1 watertight component; clips: 624 triangles / 3 components; shoes: 756 triangles / 3 components; assembly preview: 2,754 triangles / 4 mesh components, PREVIEW-ONLY |
| PlatformIO | PASS | Generic `esp32-s3-devkitc-1` compile only; not exact SuperMini board or hardware qualification |

At that historical guard commit, the source-derived roof ligament was 0.25 mm; the subsequent lower-body and face-aperture refinements below supersede that geometry. The run is retained as historical CI evidence only. The manifest still reports **18 fit-input gaps** and **PHYSICAL FIT STATUS: NOT TESTABLE**. Adapter A, PCB contact keepouts, pusher retention and thread hardware remain unqualified.


## Pusher guide section refinement — 2026-12-12

The guide body's vertical centre is offset 0.60 mm below the illustrative PCB mid-thickness. The broad shoe face and its frame aperture remain centred on the PCB mid-thickness. In the current 70 × 50 × 1.6 mm example, the body-channel roof is **0.85 mm**, while the centred contact-face aperture governs the minimum roof at **0.60 mm**; the guide leaves **3.4 mm** of material below to the cassette underside. The shoe body overlaps the contact-face profile vertically by **0.4 mm** so the two shapes remain joined in the concept geometry.

OpenSCAD asserts a minimum 0.55 mm governing roof (the lesser of the body-channel and face-aperture roofs), 2.0 mm base floor and 0.20 mm face/body overlap. The face aperture now has an independent 0.05 mm vertical clearance while retaining 0.20 mm XY clearance. These thresholds are explicitly geometry guards only. They do not establish strength, fatigue, layer adhesion, print orientation, chemical compatibility or production tolerances. The new body-drop value and guard thresholds remain ASSUMPTION. Do not infer fabrication readiness from the positive sections or watertight mesh.


## Exact-head verification — governing pusher aperture section — 2026-12-12

Head: `17cf893d4d2068564cd6de773f47a667f2da07a1`  
Run: [49008816105](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49008816105)

| Job | Result at last check | Evidence boundary |
|---|---|---|
| Python | PASS — **86 tests** | Includes manifest JSON parsing, derived pusher section assertions, pump audit and printer fit-input preflight |
| OpenSCAD | PASS | Cassette frame: 1,922 triangles / 1 watertight component; clips: 624 triangles / 3 components; shoes: 744 triangles / 3 components; assembly preview: 2,858 triangles / 4 mesh components, PREVIEW-ONLY |
| PlatformIO | PASS | Generic `esp32s3-devkitc-1` compile only; no exact SuperMini board or hardware qualification |

The CAD geometry derives a 0.85 mm body-channel roof, a 0.60 mm face-aperture roof (governing minimum), 3.4 mm base-floor web and 0.4 mm vertical face/body overlap. The SCAD and tests enforce 0.55 mm minimum roof and 2.0 mm minimum floor geometry guards. No strength, fatigue, printability or physical fit is established. The exact-head run completed successfully. PlatformIO remains compile-only evidence for the generic board target.
