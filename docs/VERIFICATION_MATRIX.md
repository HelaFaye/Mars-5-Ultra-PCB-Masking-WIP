# Verification Matrix

This document separates source inspection and simulations from bench and printer qualification. Update it whenever new evidence is generated.

| Claim / subsystem | Current evidence | Status | Evidence still required |
|---|---|---|---|
| Mars 5 Ultra LCD resolution and wavelength | Manufacturer specification: 8520 × 4320, nominal 18 µm pixel pitch, 405 nm | DOCUMENTED | Confirm exact model and firmware in target setup |
| PCB minimum line/space | No reproducible coupon micrographs or measurement record in supplied archive | UNKNOWN | Calibrated 3–10 mil line/space coupon series, multiple exposure doses, measured isolation |
| Vat outer dimensions and screw-slot geometry | CAD/BOM nominal values only | ASSUMPTION | Caliper measurements with locations, instrument and photographs |
| Carriage bolt span / spring posts | Nominal 110 × 54 mm in CAD/BOM; progress file says zero fields physically confirmed | ASSUMPTION | Measure all four post centers, diameters, heights and spring geometry |
| Rigid spring lockout | CAD concept only; changes factory carriage load path | NOT QUALIFIED | Mechanical review, actual post measurements, tramming, force/deflection checks and reversible trial |
| Lid-tube grommet | Baseline OpenSCAD export reported empty | FAIL — STATIC-VERIFIED | Rebuild profile; render both part modes; mesh and fit verification |
| Carriage flipper | CAD has disconnected yoke/fork bodies and no complete torque path | NOT A WORKING ASSEMBLY | Kinematic design, fasteners, pivot/bearing, grip actuator, stops, sensors and bench tests |
| Side enclosure | Baseline STL includes disconnected shells/supports | REVIEW REQUIRED | Define assembly/fastening strategy and inspect printed fit |
| Peristaltic pump | CAD renders; theoretical tubing gap only | SIMULATED | Actual tubing compatibility, motor current/torque, dose repeatability, leak and stall tests |
| Pump dose accuracy | Defaults of 28.5 steps/µL are not accompanied by raw gravimetric data | ASSUMPTION | Repeated gravimetric tests at several setpoints and temperatures |
| ESP32-S3 firmware | Source inspection only; PlatformIO not installed in review environment | NOT BUILT | PlatformIO CI build and board-specific compile/upload checks |
| ESP32 network security | Open fallback AP and unauthenticated actuator routes visible in source | FAIL — STATIC-VERIFIED | Authenticated and isolated interface, physical arming, E-stop, fault tests |
| USB / external 5 V isolation | BOM diode claim only; board power path not established | UNKNOWN | Exact board schematic review and powered/unpowered back-feed bench test |
| KiCad-to-GOO conversion | Python syntax passes; UVtools CLI unavailable | PARTIALLY STATIC-VERIFIED | Pinned UVtools integration, file parse/round-trip, polarity and physical exposure tests |
| GOO light-off delay patch | Fixed-offset binary mutation in script; no format parser/fixture included | NOT QUALIFIED | Model/version-specific format documentation and golden-file round-trip tests |
| Native calibration coupon | Generator syntax passes; no automated bounds tests in archive | PARTIALLY STATIC-VERIFIED | 4/6/8-zone bounds/content tests, UVtools conversion and physical coupon measurement |
| SDCP discovery / upload | Source inspection; no safe Mars 5 Ultra protocol capture in archive | UNKNOWN | Captured model-specific exchanges and mocked tests for errors, IDs, chunk ACKs and completion |
| SDCP Cmd 128 print start | Unverified command semantics/payload; code can invoke it | DISABLED / NOT QUALIFIED | Exact Mars 5 Ultra protocol source/capture, independent review and supervised non-production test |
| Automated UV synchronization | Firmware and host logic infer exposure from unverified status/sensor assumptions | NOT QUALIFIED | Confirmed sensor/telemetry mapping and bench tests |
| Blu Clear V2 handling | Manufacturer TDS/user guidance available; current project process differs | DOCUMENTED MATERIAL / UNQUALIFIED PROCESS | Coupon characterization of pigment, thin-film wash, cure, adhesion, etch and strip |
| Etch chemistry | Handoff includes unsafe homemade acid/peroxide recipe | REJECTED | Select a commercial etchant and follow its current SDS/instructions |
| Reported coupon results | Progress doc contains a 5 mil unresolved result and 4 mil pass claim; raw evidence missing | REPORTED — UNVERIFIED | Original images, files, logs, measurement method and repeat runs |

## Review-environment checks

The following were performed during the initial review:

| Check | Result | Boundary |
|---|---|---|
| Python `compileall` for scripts | PASS | Syntax only; no UVtools or printer I/O |
| OpenSCAD render: PCB jig | PASS | CAD compilation only |
| OpenSCAD render: direct carriage platen | PASS | CAD compilation only; not physical fit |
| OpenSCAD render: side enclosure | PASS | Contains disconnected bodies; assembly unresolved |
| OpenSCAD render: peristaltic pump stator | PASS | CAD compilation only |
| OpenSCAD render: carriage flipper | PASS | CAD compiles, but fork/yoke are disconnected |
| OpenSCAD render: lid-tube grommet | FAIL | Empty top-level geometry |
| PlatformIO firmware build | NOT RUN | PlatformIO unavailable in review environment |
| UVtools conversion | NOT RUN | UVtools CLI unavailable in review environment |
| Physical Mars 5 Ultra tests | NOT RUN | No target hardware controlled during review |

Do not upgrade any result in this table without a reproducible command and saved output.
