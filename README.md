# Mars 5 Ultra PCB Masking Station

**Status: experimental pre-alpha; not mechanically, electrically, chemically, or printer-qualified.**

This repository develops a reversible PCB masking / contact-lithography station using the Elegoo Mars 5 Ultra's monochrome LCD as a programmable 405 nm exposure source. The design explores registered PCB fixtures, metered UV-resist dispensing, exposure-file generation, vacuum-assisted handling, and ESP32-S3 control.

The supplied refined archive is the implementation baseline. It is not a validated build package. Read [AGENTS.md](AGENTS.md) before making changes.

## Current state

- The original lid-tube grommet generated empty geometry; its profile has been repaired and both export modes now render non-empty STL locally.
- Lockout spacer positions have been corrected to the nominal four-post coordinates, but all physical dimensions remain assumptions and rigid spring replacement remains disabled.
- The flipper is an incomplete mechanical concept; keep it disabled.
- The vat-mounted registration frame and carriage platen are not a unified assembly; board-transfer datums remain unimplemented. Characterize the Mars 5 Ultra's factory tilt-release before considering any additional vat mechanism.
- Canonical firmware is a non-actuating, network-free compile baseline. The original firmware is archived and unsafe; do not build or flash it.
- The SDCP utility is local-only metadata preflight. It does not contact, upload to, start, or monitor a printer.
- The SVG raster path is unit-tested, but no valid `.goo` output has been demonstrated. The current scripts' folder-to-`UVtoolsCmd convert` invocation is not supported by inspected UVtools v7.2.1. The source-supported replacement is `UVtoolsCmd run <seed> PCBExposure -p FileArray=...`; runtime validation and a Mars 5 Ultra seed are still outstanding. The manufacturer first-print guide references a `printing test` GOO file on the supplied USB as a candidate seed source.
- Automated tests and GitHub Actions cover Python checks, CAD export generation, and PlatformIO compilation; the exact SuperMini board and physical behavior remain unqualified.

See the [refinement plan](docs/REVIEW_AND_REFINEMENT_PLAN.md), [verification matrix](docs/VERIFICATION_MATRIX.md), and [progress/handoff](docs/PROGRESS_AND_HANDOFF.md).

## Repository layout

- `cad/` — vat registration jig, carriage platen, grommet, side enclosure, pump and exploratory flipper.
- `firmware/platformio/` — canonical ESP32-S3 non-actuating PlatformIO baseline.
- `firmware/archive/` — unsafe historical firmware snapshot; do not build or flash.
- `firmware/resin_and_vac_webui.ino` — deprecated Arduino entry point that directs builds to PlatformIO.
- `scripts/` — KiCad SVG conversion, calibration coupon generation, local-only printer-file preflight and CAD validation.
- `docs/` — BOM, engineering plan, progress/handoff and evidence records.

## Safe development workflow

1. Inspect the current branch and working tree.
2. Read [AGENTS.md](AGENTS.md), [progress and handoff](docs/PROGRESS_AND_HANDOFF.md), and the [BOM and wiring notes](docs/BOM_and_Wiring.md).
3. Run local static checks before editing.
4. Use mocks/fixtures for printer-network tests; CI must never contact or control a live printer.
5. Keep printer-control, carriage motion, UV exposure, pump/vacuum actuation and double-sided automation disabled until the relevant model-specific and physical safety gates pass.

## Tooling

Python raster tests use Pillow and `rsvg-convert`. UVtools v7.2.1 has been source-reviewed for the native Gerber/Excellon `PCBExposure` operation and its repeated `FileArray` CLI property, but runtime installation, `.goo` seed creation, operation execution and round-trip validation remain outstanding. The simple `FileArray` path defaults each file's `InvertPolarity` to false. Do not treat the present PNG-to-GOO invocation as functional. CAD validation uses OpenSCAD. Firmware compilation uses PlatformIO. The current generic ESP32-S3 board setting is provisional and must be reconciled with the exact SuperMini board revision before hardware use.

Record exact tool versions and commands in CI and handoff notes. A tool being available in a developer environment is not evidence that the target hardware works.

## Important limits

- The Mars 5 Ultra's nominal 18 µm pixel pitch is image sampling geometry, not proven PCB line/space capability.
- Dimensions in the initial CAD and BOM are assumptions until measured on the actual printer and recorded with evidence.
- A successful STL render is not a fit test. A firmware build is not a bench test. An SDCP acknowledgement is not proof of print start or completion.
- Use a commercial etchant and its SDS. Do not use or document a homemade HCl / hydrogen-peroxide etchant recipe.
- Resin cure, bake, wash, pigment, etch-resistance, and stripping conditions require manufacturer review and sacrificial-coupon characterization.

## Project records

- [Mechanical and optical interface contract](docs/MECHANICAL_OPTICAL_INTERFACE.md)
- [Engineering refinement plan](docs/REVIEW_AND_REFINEMENT_PLAN.md)
- [Verification matrix](docs/VERIFICATION_MATRIX.md)
- [Progress and handoff](docs/PROGRESS_AND_HANDOFF.md)
- [BOM and wiring](docs/BOM_and_Wiring.md)
