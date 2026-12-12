# Verification Matrix

This document separates source inspection and simulations from bench and printer qualification. Update it whenever new evidence is generated.

| Claim / subsystem | Current evidence | Status | Evidence still required |
|---|---|---|---|
| Mars 5 Ultra LCD resolution and wavelength | Manufacturer specification: 8520 × 4320, nominal 18 µm pixel pitch, 405 nm | DOCUMENTED | Confirm exact model/firmware; measure exposure at board plane |
| PCB minimum line/space | No reproducible coupon micrographs or measurements | UNKNOWN | Calibrated 3–10 mil line/space series, multiple doses, measured isolation and repeatability |
| Vat outer dimensions and screw-slot geometry | CAD/BOM nominal values only | ASSUMPTION | Caliper measurements with locations, instrument and photographs |
| Carriage bolt span / spring posts | Nominal 110 × 54 mm in CAD/BOM; supplied progress says zero physical fields confirmed | ASSUMPTION | Measure all four post centers, diameters, heights, spring geometry and clearance |
| Rigid spring lockout | Four CAD sleeves now at nominal post coordinates; rigid load path remains experimental | NOT QUALIFIED / DO NOT INSTALL | Actual post measurements, load-path review, spring/preload review, tramming and reversible trial |
| Lid-tube grommet | Repaired profile; both export modes produce non-empty STL in local OpenSCAD run | STATIC-VERIFIED | Measure hood corner geometry and fit a printed coupon without stressing acrylic |
| Carriage flipper | CAD yoke/fork compile but remain separate, incomplete bodies | NOT A WORKING ASSEMBLY | Kinematic design, pivot/bearing, drive linkage, grip, stops, position sensing, E-stop and bench qualification |
| OEM vat tilt-release | ELEGOO documents the feature; independent review shows the vat tilting during layer release and clearance around the tank | DOCUMENTED FEATURE / UNQUALIFIED INTERFACE | Measure pivot, travel, swept envelope, dynamic clearances, load path and suitability for PCB peel; do not duplicate the mechanism |
| Separate external vat cradle | Historical handoff proposed a left-hinged cradle, but the printer has an OEM tilt-release mechanism | DEFERRED / NOT JUSTIFIED | First characterize OEM motion; only design a supplemental support if necessary and ensure it does not restrain factory movement |
| Exposure stack / artwork polarity | Assumed stack is LCD → FEP → resist → copper face → FR4 → carriage; no golden SVG/raster polarity fixture | ASSUMPTION | Confirm orientation on target machine; raster fixture with measured pixel polarity, registration marks, front/back transform and physical coupon |
| Side enclosure | Both CAD modes compile; disconnected supports/brackets remain | REVIEW REQUIRED | Define assembly/fastening strategy; verify clearance and fit |
| Peristaltic pump | CAD compiles; theoretical geometry only | SIMULATED | Tube compatibility, motor torque/current, temperature, stall/leak and dose testing |
| Pump dose accuracy | 28.5 steps/µL default has no raw gravimetric calibration record | ASSUMPTION | Repeated gravimetric tests at multiple doses and temperatures |
| Vacuum retention during peel | 20 mm bellows cup and 5 V pump are proposed; no measured hold pressure/leak rate or power-loss response | NOT QUALIFIED | Pressure sensing, check valve/reservoir assessment, hold/leak/lift-force tests and defined failure response |
| ESP32-S3 firmware | Non-actuating baseline committed; hosted PlatformIO compile passed | STATIC-VERIFIED / COMPILED | Exact SuperMini board identification, board upload and bench tests |
| Active firmware network surface | Canonical firmware contains no Wi-Fi or web server initialization; archived legacy sketch is unsafe and not built | STATIC-VERIFIED (source review) | Verify deployed binary/source identity when hardware is used |
| Actuator default state | `MARS5_ENABLE_ACTUATORS=0`, compile-time assertion requires 0; safe outputs forced in setup/loop | STATIC-VERIFIED | Electrical bench validation of polarity, reset behavior and downstream power stage |
| USB / external 5 V isolation | BOM diode claim only; board power path not established | UNKNOWN | Exact board schematic and powered/unpowered back-feed test |
| SVG-to-raster preparation | Alpha-preserving SVG rendering, white=LCD-on / black=LCD-off convention, required board dimensions, bounded placement and optional X mirror/inversion implemented; 31-test CI run exercises librsvg | STATIC-VERIFIED (raster only) | Known-good KiCad SVG plot, registration/polarity correlation with Gerber output and physical coupon |
| Mars 5 Ultra GOO seed | No validated fixture in repository; ELEGOO first-print guide identifies a `printing test` `.goo` on the supplied USB, but does not publish the binary | UNKNOWN / CANDIDATE PROVENANCE SOURCE | Obtain original USB fixture, record SHA-256/source, inspect metadata, and open/save/reopen with pinned UVtools without altering the original |
| UVtools Gerber/Excellon PCB Exposure operation | v7.2.1 `UVtoolsCmd run` accepts `PCBExposure`; repeated `-p FileArray=...` populates its `string[]` file list. Maintainer confirmed this design in issue #1127. FileArray entries default `InvertPolarity=false`. | SOURCE-VERIFIED / NOT RUNTIME-VERIFIED | Verify CLI syntax on installed v7.2.1; obtain Mars 5 Ultra seed; run disposable operation; test Excellon polarity; inspect layers and reopen/round-trip |
| Former PNG-directory-to-GOO calls | Removed from both raster generators; those scripts now emit PNG reference files only. Native Gerber/Excellon GOO generation is handled by the separate UVtools wrapper | REMOVED / NATIVE WRAPPER SOURCE-REVIEWED, NOT RUNTIME-VERIFIED | Obtain a known-good Mars 5 Ultra seed; run the wrapper with UVtools v7.2.1; inspect generated layer rasters and parser round-trip; verify Excellon polarity |
| GOO light-off delay | Fixed-offset mutation removed; non-zero values rejected | STATIC-VERIFIED | Supported native file-format/API implementation and golden-file verification |
| KiCad SVG transparency and LCD placement | Synthetic alpha fixture, polarity inversion, X mirror, pixel-size match, active-area bounds and coordinate placement covered by Python CI run 17; librsvg integration fixture executed | STATIC-VERIFIED (31-test CI run) | Validate actual KiCad plot settings and physical board-to-LCD fiducial registration |
| Common mechanical / optical datums | Coordinate frames and inferred stack documented; vat-frame and carriage-platen origins remain unrelated assumptions | DOCUMENTED / NOT MEASURED | Measure vat-to-LCD and carriage-to-LCD transforms; select board-transfer topology and verify clearances |
| Board 3-2-1 registration | Proposed A/B/C support-and-edge scheme documented; not implemented as complete CAD | DESIGN PROPOSAL ONLY | Design and measure locators, clamp force, flatness, repeatability and peel displacement |
| Native calibration coupon | Geometry helper and tests for 4/6/8 zones, bounds, and invalid offsets | STATIC-VERIFIED | UVtools conversion, file inspection, physical coupon measurement |
| SDCP discovery/upload | Tool is now local-only; no network imports or sockets | STATIC-VERIFIED | Safe model-specific read-only captures before considering separate upload implementation |
| SDCP print start / Cmd 128 | No network path in current uploader; semantics unverified | DISABLED / NOT QUALIFIED | Exact Mars 5 Ultra protocol evidence, independent review, supervised non-production test |
| Automated UV synchronization | Removed from canonical firmware baseline | DISABLED / NOT QUALIFIED | Validated physical detector or telemetry mapping and fail-safe interlocks |
| Blu Clear V2 handling | Manufacturer TDS/user guidance available; thin-film process is not characterized | DOCUMENTED MATERIAL / UNQUALIFIED PROCESS | Manufacturer-reviewed wash/cure; coupon tests for pigment, adhesion, etch, stripping |
| Etch chemistry | Homemade acid/peroxide mixture rejected in revised workflow | REJECTED | Select commercial etchant and follow current SDS/instructions |
| Reported coupon results | Supplied progress notes include claims but not raw reproducible evidence | REPORTED — UNVERIFIED | Original images, artwork, exposure file, logs, measurement method and repeat runs |

## Automated checks

[Latest earlier baseline CI run 19](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48790847964) on commit `2077bb66b9cf840e0496e2a52fedf212682c6cce` passed all three jobs. The updated engineering-baseline branch was rechecked after the CAD guard and native Gerber wrapper changes: [push run 39](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48907501784) and [PR run 40](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48907508542) both completed successfully on code head `b370b5cb7cbc9adc776b17a512a8a14f16536769`. Each run: Python **36 passed**, OpenSCAD export validation passed, and PlatformIO compile passed for the provisional `esp32-s3-devkitc-1` target only.

Earlier implementation run: [CI run 17](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48789887603), implementation commit 2b0ef8af34574d7f2fbece1af2612cf871276e4c:

| Job | Result | Boundary |
|---|---|---|
| Python tests | PASS — **31 passed** | Includes actual librsvg transparent-SVG fixture; deterministic local conversion/geometry tests, no printer |
| OpenSCAD export validation | PASS — **15/15 modes** | OpenSCAD 2021.01; non-empty structurally checked STL only, not watertightness/fit/strength |
| ESP32-S3 PlatformIO compile | PASS | Compile only against provisional esp32-s3-devkitc-1; no physical board upload |

[GitHub Actions run 18](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48790203599), documentation follow-up commit 72c0bea31a5c53c14fd43109dc44a68afa349bd9:
- Python tests: PASS.
- OpenSCAD export validation: PASS.
- PlatformIO compile: PASS (generic ESP32-S3 compile target only).

## Not run / outstanding

| Check | Result | Boundary |
|---|---|---|
| UVtools conversion / .goo parse and round-trip | NOT RUN | CLI/golden fixture not yet pinned or exercised |
| Actual KiCad plot fixture | NOT RUN | Synthetic SVG fixture only |
| Physical ESP32-S3 test | NOT RUN | No board upload, actuator, or electrical bench test |
| Physical Mars 5 Ultra test | NOT RUN | No printer protocol, vat-motion, exposure, or mechanical test |
| Vacuum/retention/peel test | NOT RUN | No pressure, leak, movement or force data |
| Resin / copper / etch process | NOT RUN | No physical coupon characterization |

Do not upgrade any result without reproducible output and preserved evidence.


## UVtools CLI source review update — 2026-12-11

UVtools v7.2.1 source confirms the supported headless collection-population path: `UVtoolsCmd run <input-file> PCBExposure -p FileArray=<path> -p FileArray=<path> ... -o <output-file>`. `RunCommand` supports repeated properties; `ReflectionPropertyValue.SetProperties` aggregates repeated values for `string[]`; `OperationPCBExposure.FileArray` converts paths to `PCBExposureFile` entries. The maintainer documented the same command shape in [issue #1127](https://github.com/sn4k3/UVtools/issues/1127), closing the dedicated subcommand request because `run` supports it.

This is source-level evidence only. No seed or generated GOO has been runtime-tested. `FileArray` creates entries with default `InvertPolarity=false`; per-file Excellon polarity is a separate unresolved test/configuration requirement.


## Follow-up verification — 2026-12-11

| Area | Updated result | Evidence / remaining boundary |
|---|---|---|
| Carriage spring-lockout CAD export | DEFAULT DENIED; explicit CAD-only opt-in render passed hosted CI | On OpenSCAD 2021.01, the committed validator confirmed default mode 2 rejection, explicit `spring_lockout=true` rendering a 1,536-triangle STL, and rejection of selector 99. No fit, load, spring replacement, or tramming qualification. |
| CAD validator | PASS in push run 39 and PR run 40 | `scripts/validate_cad.py` passed all 15 ordinary export modes plus default-deny lockout, explicit opt-in export, and invalid-selector regression checks. STL checks are structural only; they do not prove manifoldness, fit, or strength. |
| SVG / calibration raster generators | PNG reference-only | Unsupported PNG-directory-to-GOO conversion calls removed. PNG output is not a printer file. |
| Native UVtools Gerber/Excellon wrapper | SOURCE-REVIEWED / STRUCTURALLY TESTED; NOT RUNTIME-VERIFIED | `scripts/gerber_to_mars5_goo.py` builds repeated `FileArray` CLI properties, preserves seed, refuses overwrite, and validates outline/artwork. Requires actual Mars 5 Ultra seed and UVtools v7.2.1 runtime verification. Excellon per-file polarity remains unresolved. |
| Mars 5 Ultra GOO parser / round-trip | BLOCKED | No golden seed in repository or conversation attachment. Obtain the manufacturer-supplied USB `printing test` file, record provenance and SHA-256, and use a disposable copy. |

No physical printer, ESP32 board, motion, vacuum, resin, UV exposure, upload, or chemical process test was performed in this follow-up. The PlatformIO result is compile-only.


## Prior-art compatibility review — 2026-12-11

| Reference | Reusable evidence | Compatibility status |
|---|---|---|
| Photonic Etcher, MIT, commit `7e304390eb01825aa3515fc29dbf1e6228529e01` | Gerber ZIP import, stackup rendering, per-layer masks, previews, drill subtraction, inversion, per-side flips, anchors/offsets | STRONG SOFTWARE REUSE CANDIDATE; Anycubic binary serializers are NOT compatible with Mars 5 Ultra GOO |
| QwicktracePCB, MIT, commit `da129493096f6861ddb37b46a00a008400afb3a4` | Coordinate model, board bounds, profiles, alignment/deskew, two-sided workpiece process | DESIGN/ALGORITHM REFERENCE; do not port Electron/CNC integrations or unverified manual Gerber rewriting |
| UGA PCB exposure workflow, April 2026 | Gerber-to-pixel flow, printer-resolved masks, fixture at vat mounting points, FEP screen protection, manual double-sided flip | CLOSEST PCB PROCESS PRECEDENT; source-tested on Halot-One Plus at ~40 µm/pixel, not Mars 5 Ultra |
| Wu et al., Small Methods 2025 | Direct MSLA LCD mask photolithography approaching 20 µm features on photoresist-coated silicon | PHYSICAL PRINCIPLE SUPPORTED; not PCB chemical/process qualification |
| UGA `.uvp` intermediate | Three PNG slices packaged with `config.json`, `slice/`, `preview/` | NOT CONFIRMED against pinned UVtools v7.2.1 GenericZIP (`.zip` + `manifest.uvtools`); do not replace the current native PCBExposure path without a disposable runtime test |

No code from these prior-art repositories has been copied into the project in this review. No hardware or chemical process was qualified.


## CAD selector hardening — 2026-12-11

| Area | Updated check | Boundary |
|---|---|---|
| Invalid OpenSCAD export selectors | CI invokes every CAD file with `export_part=99` and requires an explicit `Unsupported export_part` assertion | Prevents silent wrong-part exports; does not validate geometry fit, watertightness, assembly or strength |


## Archived prior-art source set — 2026-12-11

| Evidence set | Status | Preserved content / boundary |
|---|---|---|
| Photonic Etcher source | ARCHIVED / EXACT BLOB VERIFIED | 32 files from commit `7e304390eb01825aa3515fc29dbf1e6228529e01`; MIT license, application source, manifests/lockfile and workflows. Anycubic serializer is not compatible with Mars 5 Ultra GOO. |
| QwicktracePCB source | ARCHIVED / EXACT BLOB VERIFIED | 74 files from commit `da129493096f6861ddb37b46a00a008400afb3a4`; MIT license, PCB parse/transform/alignment/exposure modules, profiles and relevant documentation. |
| Qwicktrace example exposure design | ARCHIVED / EXACT BLOB VERIFIED | Gerber, Excellon, KiCad and nine STL exports are preserved as source/example assets. Not physically measured or compatible with the Mars 5 Ultra without redesign. |
| Snapshot provenance | VERIFIED | `references/prior-art/ARCHIVE_INDEX.md` maps every mirrored file to the original upstream blob SHA-1; all 106 mirrored file IDs and sizes match their pinned upstream Git trees. |
| Executable integration | NOT STARTED | Archive only; no upstream controller or file serializer is used in the station at runtime. |



## Real Gerber fixture contract — 2026-12-11

| Evidence set | Status | Coverage / boundary |
|---|---|---|
| Qwicktrace Exposure-control fixture | STATIC-VERIFIED / REGRESSION TESTED | Preserved Gerber X2 top/bottom copper, solder mask, legend, paste and profile; metric Excellon; wrapper path acceptance, repeated FileArray and seed immutability. Does not prove UVtools parses or renders the files. |
| Qwicktrace `.gbrjob` descriptor | STATIC-VERIFIED / REJECTED AS INPUT | Metadata descriptor is not forwarded as artwork; individual Gerber/Excellon files are passed instead. |
| UVtools GOO output from real fixture | BLOCKED | Still requires original Mars 5 Ultra seed and UVtools v7.2.1 runtime/round-trip check; Excellon per-file polarity remains unverified. |


## STL mesh topology checks — 2026-12-11

| Check | Status | Boundary |
|---|---|---|
| Binary/ASCII STL decoding | REGRESSION TEST ADDED | Binary length/count and ASCII parse; includes binary header beginning with `solid` |
| Connected components | REGRESSION TEST ADDED | One for ordinary parts; two for flipper combined; four for explicit lockout spacer mode |
| Watertight edge topology | REGRESSION TEST ADDED | Every undirected edge must appear exactly twice |
| Degenerate facets | REGRESSION TEST ADDED | Cross-product degeneracy detection |
| CAD bounds | REGRESSION TEST ADDED | Reports mm bounds; no printer fit envelope is claimed |
| Physical fit/strength/printability | NOT VERIFIED | Requires physical measurement and controlled testing |


## OpenSCAD topology findings — 2026-12-11

| Export | Observed components | Mesh topology | Disposition |
|---|---:|---|---|
| Side station enclosure main box, mode 1 | 4 | Watertight components | Multi-part assembly remains unresolved; define fasteners/interfaces |
| Flipper yoke, mode 1 | 2 | Watertight components | Exploratory geometry defect/incomplete yoke; no physical use |
| Flipper combined, mode 3 | 2 | Watertight components | Not a qualified assembled mechanism; actual part boundaries differ from a simple yoke + fork assumption |
| Other ordinary exports | 1 each | Watertight components | Static mesh only |
| Explicit platen lockout mode 2 | 4 | Four watertight spacers | Still denied by default; not permission to replace carriage springs |


## Gerber Job File intake — 2026-12-11

| Check | Status | Boundary |
|---|---|---|
| Qwicktrace `.gbrjob` expansion | REGRESSION TEST ADDED | Expands nine relative layer paths and a separately supplied Excellon file into repeated FileArray items; manifest is not forwarded as artwork |
| Path traversal/absolute path rejection | REGRESSION TEST ADDED | Rejects absolute, drive-qualified and parent-relative paths; resolves symlinks and rechecks project containment |
| UVtools parsing/GOO generation | BLOCKED | Requires original Mars 5 Ultra seed and v7.2.1 runtime/round-trip validation |


## Gerber Job File function selection — 2026-12-11

| Check | Status | Boundary |
|---|---|---|
| Explicit artwork layer selection | REGRESSION TEST ADDED | Requires exact `--job-file-function`; test selects only top copper plus auto-added profile and separate drill |
| Unselected layer exclusion | REGRESSION TEST ADDED | Negative solder mask, bottom copper, paste and legend do not silently become exposure slices |
| Selected negative job polarity | REGRESSION TEST ADDED | Rejected because UVtools v7.2.1 FileArray doesn't map `.gbrjob` FilePolarity to InvertPolarity |
| UVtools Gerber render and GOO round-trip | BLOCKED | Requires actual Mars 5 Ultra GOO seed; Excellon polarity unresolved |


## Excellon merge and Gerber polarity contract — 2026-12-11

| Check | Status | Boundary |
|---|---|---|
| Drill subtraction merge | REGRESSION TEST ADDED | Excellon input rejected without `--merge-files`; merged mode draws black drill geometry into shared Gerber matrix |
| Drill-only mask rejection | STATIC CONTRACT | At least one Gerber artwork layer required; Excellon not considered sufficient artwork |
| Negative X2 FilePolarity rejection | REGRESSION TEST ADDED | Handles both .gbrjob selected layer metadata and direct Gerber file header; prevents silently passing negative solder-mask art through unsupported per-file polarity |
| Positive Gerber / resist cure polarity | NOT QUALIFIED | Requires image inspection with actual seed and sacrificial coupon |


| .gbrjob symlink escape | REGRESSION TEST ADDED | Resolves project-relative symlinks and rejects a target outside the manifest directory |


| Disconnected-body diagnostics | REGRESSION TEST ADDED | STL report includes triangle count and min/max bounds per component, sorted deterministically; helps diagnose detached CAD islands without changing geometry |


## Per-component CAD diagnostics — 2026-12-11

Hosted OpenSCAD 2021.01 static output, commit `b4a9bc760379b96d7601e208ae5e9e37c6855c1a`:

| Export | Component count and bounds | Finding |
|---|---|---|
| Flipper yoke mode 1 | 32 tri: `(-10,-34,-40)`–`(6,-12,14)`; 404 tri: `(45,-35,6)`–`(65,35,12)` | Pivot/arm and mounting plate separated by 39 mm in X; not a connected yoke |
| Flipper fork mode 2 | 60 tri, `(-88,-32,2.3)`–`(-10,-14,11)` | One closed component |
| Flipper combined mode 3 | 96 tri: `(-88,-34,-40)`–`(6,-12,14)`; 404 tri: `(45,-35,6)`–`(65,35,12)` | Fork connects to arm block, mounting plate remains isolated |
| Side enclosure mode 1 | Pod 268 tri; shell 1,488 tri; supports 112 tri each | 4 face-contact but non-fused components; no fastening/retention qualified |

Bounds are model-space millimetres. Component counts, watertightness and bounds are static mesh results only. They are not fit, printability, load, strength or assembly validation.


| Job FileFunction vs Gerber X2 header | REGRESSION TEST ADDED | Cross-checks selected/profile manifest classification against the actual referenced Gerber header; mismatched top/bottom or layer-function labels are rejected |


| KiCad Profile shorthand | REGRESSION TEST ADDED | Accepts job FileFunction `Profile` ↔ Gerber X2 `Profile,NP`; copper FileFunction mismatches remain rejected |


| Triangle winding consistency | REGRESSION TEST ADDED | Closed STL edges must be used by adjacent faces in opposite directions; reversed-face fixture detects inconsistent winding |


## UVtools PCBExposure output semantics — 2026-12-11

| Source-reviewed rule | Status | Implication |
|---|---|---|
| Recognized board outline/profile file is bounds-only | SOURCE-REVIEWED | UVtools `orderFiles` excludes `IsBoardOutline`; profile is not an exposure layer |
| TopLeft anchor requires outline | SOURCE-REVIEWED / WRAPPER-VALIDATED | Add `.gko` or recognized Edge_Cuts/Outline/Profile reference |
| Excellon drawn after Gerber into merged raster | SOURCE-REVIEWED / WRAPPER-ENFORCED | Reject any supplied `.drl`/`.xln` unless `--merge-files` is enabled |
| Separate-side output | PROCESS PLAN | Generate top and bottom as separate files for manual flip; do not assume one merged raster represents a two-sided PCB workflow |
| Real Mars 5 Ultra GOO output | BLOCKED | Requires original Mars 5 Ultra seed and runtime parser/round-trip plus image inspection |


## Single-side-per-GOO guard — 2026-12-11

| Check | Status | Boundary |
|---|---|---|
| Mixed Top/Bottom `.gbrjob` selection | REGRESSION TEST ADDED | Rejects simultaneous `Copper,L1,Top` and `Copper,L2,Bot` in one output |
| Mixed direct Gerber X2 sides | REGRESSION TEST ADDED | Detects Top/Bot side values in direct Gerber `TF.FileFunction` headers and rejects superposition |
| Separate-side output | PROCESS PLAN | Two invocations, distinct GOO outputs, manual board flip; no powered flipper or automated printer sequence |


## Peristaltic pump static geometry review — 2026-12-11

| Derived interface | Result | Evidence state / required next check |
|---|---:|---|
| Roller-to-stator radial gap | 1.75 mm | Derived from assumed geometry; compare with actual tube OD/ID and manufacturer compression guidance |
| Gap relative to tubing | 2.25 mm below assumed OD; 0.25 mm below assumed ID | Geometric occlusion target only; measure delivered flow, force/torque and tube fatigue on isolated fixture |
| Bearing pin / bore | 7.85 / 8.0 mm; 0.15 mm nominal diametral clearance | Nominal tolerance only; confirm bearing maker's bore and printed pin dimensions |
| Rotor / stator channel centre Z | 6.0 / 6.5 mm; 0.5 mm local-frame offset | No assembly transform; model before changing parts |
| Rotor plate / stator floor | 2.5 mm plate at Z=0–2.5; 3 mm floor web outside Ø23.2 mm bore | Naive same-origin interference; actual relative orientation/position unresolved |
| Pump operation / fluid delivery | NOT TESTED | Requires actual tube/bearing/motor specs, isolated assembly, measured flow/torque, safety review |


## CAD report classification — 2026-12-11

| Export state | CI label | Meaning |
|---|---|---|
| Expected single watertight body | PASS | Static mesh checks passed; still not a fit/strength qualification |
| Flipper yoke / combined | KNOWN-ISSUE | Watertight islands but disconnected mounting plate; explicitly NOT FOR FABRICATION |
| Side-station enclosure main body | KNOWN-ISSUE | Multiple body assembly has no verified fastening; assembly not qualified |
| Explicit platen lockout spacers | PASS (EXPLICIT OPT-IN ONLY) | Four watertight sleeves, still denied by default |
