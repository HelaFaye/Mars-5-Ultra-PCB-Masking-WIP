# Progress and Handoff

Review date: 2026-12-11  
Working repository: `HelaFaye/Mars-5-Ultra-PCB-Masking-WIP`  
Working branch: `review/engineering-baseline`  
Source implementation commit tested by CI: `afb0ea795c5faa8273e551c1361a463f1689f4de`  
Implementation baseline: `mars5_ultra_pcb_refined.zip`  
Historical document: `mars5_ultra_pcb_handoff.pdf`

## Current status

The initial source archive has been imported into the working branch. The root `AGENTS.md` follows the shared eight-section structure from OmniCortex with Mars 5 Ultra-specific safety, evidence, and verification rules. Engineering plan, verification matrix, README, and provisional BOM/wiring notes are present.

The project remains **experimental / pre-alpha**. No printer write/control action was performed. No physical fit, electrical, firmware-on-board, UV exposure, chemical, pump, vacuum, or PCB-process qualification was performed.

## Source review and changes

- Repaired the empty lid-tube grommet L-profile. Both documented export modes render non-empty STL.
- Corrected lockout spacer coordinates to the nominal four post centers (±55 mm X, ±27 mm Y); these dimensions remain unmeasured assumptions. Rigid spring replacement remains disabled by default and is not approved for installation.
- Marked the flipper as exploratory / incomplete; CAD exports compile but yoke and fork remain separate, unqualified bodies.
- Preserved the original side enclosure design; disconnected bodies still need an explicit assembly/fastening strategy.
- Replaced the canonical PlatformIO firmware with a non-actuating baseline: no Wi-Fi, web server, pump, vacuum, servo, or printer control is enabled. A compile-time assertion prevents enabling actuators in this baseline. The unsafe original firmware is kept only as a clearly marked archive and must not be built or flashed.
- Retained `mars5_sdcp_upload.py` as a local-only .goo metadata preflight. Network discovery, upload, print-start, telemetry-driven control, and dual-side operations fail closed.
- Removed fixed-offset binary `.goo` light-off-delay mutation. Non-zero light-off values are rejected until a supported format/API path is verified.
- Added coupon-image geometry tests, local-only SDCP tests, a CAD export validator, and a GitHub Actions workflow for Python, OpenSCAD, and PlatformIO.
- Updated the BOM evidence labels; no nominal printer/carriage dimensions are called physically verified.

## Checks run locally

From `/mnt/data/mars5_review` on the review host:

- `pytest -q`: **20 passed**.
- `python -m compileall -q scripts tests`: **PASS**.
- `python scripts/validate_cad.py`: **15/15 export modes passed** with OpenSCAD 2021.01. STL validation checks non-empty outputs, structural length/facet markers, and finite coordinates. It does not prove watertightness, assembly fit, printability, or mechanical strength.

## GitHub Actions

[CI run 1](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48778586999) completed with **success** on source commit `afb0ea795c5faa8273e551c1361a463f1689f4de`:

- Python tests: PASS.
- OpenSCAD export validation: PASS.
- ESP32-S3 PlatformIO compile: PASS.

The PlatformIO result is a compile check using the provisional `esp32-s3-devkitc-1` target, not proof of compatibility with the exact SuperMini PCB revision.

## Not run / outstanding

- UVtools CLI and `rsvg-convert` were unavailable locally. No actual .goo file was created or parsed in this review.
- No SDCP exchange was made with a printer.
- No ESP32-S3 board was flashed or connected to actuators.
- No physical Mars 5 Ultra, resin, FEP, copper, etchant, vacuum, or mechanical fixture test was performed.

## Safety state

- Printer SDCP print-start/motion control: disabled in the local-only uploader; model/firmware protocol not qualified.
- Pump/vacuum/servo operation: hard-disabled in canonical PlatformIO baseline; no qualified physical E-stop or power design exists.
- Archived legacy firmware: unsafe; open fallback AP and unauthenticated actuator routes. Do not build or flash it.
- Dual-side flipper: unqualified incomplete concept; do not operate.
- Rigid carriage spring replacement: unqualified; do not install.
- HCl / hydrogen-peroxide etch recipe: rejected; use a commercial etchant and its SDS.
- Resin thermal bake / acetone strip: unqualified; require manufacturer confirmation and sacrificial-coupon evidence.

## Next safe tasks

1. Refine and qualify mechanical datums using actual printer measurements; do not install rigid spring spacers.
2. Add more rigorous CAD inspection for connected components, mesh integrity, and measured-envelope checks.
3. Pin/document the UVtools CLI version and build a golden .goo parsing/round-trip test; keep printer start disabled.
4. Review the exact ESP32-S3 SuperMini board schematic, power architecture, fuse, driver, and physical E-stop design before writing any actuator implementation.
5. Obtain resin manufacturer confirmation and characterize process variables on sacrificial coupons using a commercial etchant.
6. Replace remaining assumptions with dated measurement records and raw evidence when target hardware becomes available.

## Review PR\n\nDraft PR: [#1 — Initial engineering review and safety-first project baseline](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/pull/1). The PR remains open and unmerged.\n\n## Handoff rule

At every subsequent session close, record the current branch and exact commit, files changed, exact commands and CI links, evidence level achieved, remaining blockers, and next safe steps. Never use “verified” without naming the method and preserving its output.
