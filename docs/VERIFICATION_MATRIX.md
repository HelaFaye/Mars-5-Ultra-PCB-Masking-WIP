# Verification Matrix

This document separates source inspection and simulations from bench and printer qualification. Update it whenever new evidence is generated.

| Claim / subsystem | Current evidence | Status | Evidence still required |
|---|---|---|---|
| Mars 5 Ultra LCD resolution and wavelength | Manufacturer specification: 8520 × 4320, nominal 18 µm pixel pitch, 405 nm | DOCUMENTED | Confirm exact model/firmware; measure exposure at board plane |
| PCB minimum line/space | No reproducible coupon micrographs or measurements | UNKNOWN | Calibrated 3–10 mil line/space series, multiple doses, measured isolation and repeatability |
| Vat outer dimensions and screw-slot geometry | CAD/BOM nominal values only | ASSUMPTION | Caliper measurements with locations, instrument and photographs |
| Carriage bolt span / spring posts | Nominal 110 × 54 mm in CAD/BOM; supplied progress says zero physical fields confirmed | ASSUMPTION | Measure all four post centers, diameters, heights, spring geometry and available clearance |
| Rigid spring lockout | Four CAD sleeves now placed at nominal post coordinates; rigid load path remains experimental | NOT QUALIFIED / DO NOT INSTALL | Actual post measurements, load-path review, spring/preload review, tramming and reversible trial |
| Lid-tube grommet | Repaired profile; both export modes produce non-empty STL in local OpenSCAD run | STATIC-VERIFIED | Measure hood corner geometry and fit a printed coupon without stressing acrylic |
| Carriage flipper | CAD yoke/fork compile but remain separate, incomplete bodies | NOT A WORKING ASSEMBLY | Kinematic design, pivot/bearing, drive linkage, grip, stops, position sensing, E-stop and bench qualification |
| Side enclosure | Both CAD modes compile; disconnected supports/brackets remain | REVIEW REQUIRED | Define assembly/fastening strategy; verify clearance and fit |
| Peristaltic pump | CAD compiles; theoretical geometry only | SIMULATED | Tube compatibility, motor torque/current, temperature, stall/leak and dose testing |
| Pump dose accuracy | 28.5 steps/µL default has no raw gravimetric calibration record | ASSUMPTION | Repeated gravimetric tests at multiple doses and temperatures |
| ESP32-S3 firmware | Non-actuating baseline committed; GitHub PlatformIO job in progress at handoff | STATIC-VERIFIED / BUILD PENDING | Passing CI compile, exact SuperMini board identification, board upload and bench tests |
| Active firmware network surface | Canonical firmware contains no Wi-Fi or web server initialization; archived legacy sketch is unsafe and not built | STATIC-VERIFIED (source review) | Verify deployed binary/source identity once actual hardware is used |
| Actuator default state | `MARS5_ENABLE_ACTUATORS=0`, compile-time assertion requires it remain 0; safe outputs forced in setup/loop | STATIC-VERIFIED | Electrical bench validation of polarity, reset behavior and downstream hardware power stage |
| USB / external 5 V isolation | BOM diode claim only; board power path not established | UNKNOWN | Exact board schematic and powered/unpowered back-feed test |
| KiCad-to-GOO conversion | Input/range checks and UVtools CLI lookup added; no UVtools runtime available | PARTIALLY STATIC-VERIFIED | Pinned UVtools version, renderer test, .goo parser/round-trip, polarity/mirror and physical exposure |
| GOO light-off delay | Fixed-offset mutation removed; non-zero values rejected | STATIC-VERIFIED | Supported native file-format/API implementation and golden-file verification |
| Native calibration coupon | Geometry helper and tests for 4/6/8 zones, bounds, and invalid offsets | STATIC-VERIFIED | UVtools conversion, file inspection, physical coupon measurement |
| SDCP discovery/upload | Tool is now local-only; no network imports or sockets | STATIC-VERIFIED | Safe model-specific read-only captures before considering separate upload implementation |
| SDCP print start / Cmd 128 | No network path in current uploader; semantics unverified | DISABLED / NOT QUALIFIED | Exact Mars 5 Ultra protocol evidence, independent review, supervised non-production test |
| Automated UV synchronization | Removed from canonical firmware baseline | DISABLED / NOT QUALIFIED | Validated physical detector or telemetry mapping and fail-safe interlocks |
| Blu Clear V2 handling | Manufacturer TDS/user guidance available; thin-film process is not characterized | DOCUMENTED MATERIAL / UNQUALIFIED PROCESS | Manufacturer-reviewed wash/cure; coupon tests for pigment, adhesion, etch, stripping |
| Etch chemistry | Homemade acid/peroxide mixture removed from recommended workflow | REJECTED | Select commercial etchant and follow current SDS/instructions |
| Reported coupon results | Supplied progress notes include claims but not raw reproducible evidence | REPORTED — UNVERIFIED | Original images, artwork, exposure file, logs, measurement method and repeat runs |

## Review-environment checks

| Check | Result | Boundary |
|---|---|---|
| Python `compileall` for scripts/tests | PASS | Syntax only |
| Python pytest | **20 passed** | Unit tests for coupon raster geometry and local-only upload guard |
| OpenSCAD render matrix | **15/15 passed**, OpenSCAD 2021.01 | Non-empty structurally valid STL only; not watertightness, printability, fit or physical strength |
| GitHub Actions Python job | PASS on `afb0ea795c5faa8273e551c1361a463f1689f4de` | Hosted CI, deterministic tests only |
| GitHub Actions OpenSCAD job | Pending at handoff time | Await hosted result |
| GitHub Actions PlatformIO job | Pending at handoff time | Compile only; generic board target does not qualify exact SuperMini |
| PlatformIO local firmware build | NOT RUN | PlatformIO unavailable in review environment |
| UVtools conversion | NOT RUN | UVtools CLI unavailable |
| Physical ESP32-S3 tests | NOT RUN | No board/actuator bench test |
| Physical Mars 5 Ultra tests | NOT RUN | No printer control or physical printer qualification |

Do not upgrade any result in this table without a reproducible command and saved output.
