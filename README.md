# Mars 5 Ultra PCB Masking Station

**Status: experimental pre-alpha; not mechanically, electrically, chemically, or printer-qualified.**

This repository develops a reversible PCB masking / contact-lithography station using the Elegoo Mars 5 Ultra's monochrome LCD as a programmable 405 nm exposure source. The design explores registered PCB fixtures, metered UV-resist dispensing, exposure-file generation, vacuum-assisted handling, and ESP32-S3 control.

The supplied refined archive is the starting implementation. It is not a validated build package. Read [AGENTS.md](AGENTS.md) before making changes.

## Current state

The initial source review found:

- one CAD export that is empty in the archive baseline;
- lockout spacer placement that does not match the stated carriage hole pattern;
- a flipper concept that is not a mechanically complete assembly;
- open / unauthenticated actuator endpoints in the firmware;
- printer start and status assumptions that are not established for the Mars 5 Ultra firmware;
- resin processing instructions that exceed or diverge from the resin manufacturer's documented guidance;
- no reproducible CI, automated test suite, or retained raw evidence for the reported process pass.

See [the refinement plan](docs/REVIEW_AND_REFINEMENT_PLAN.md) and [verification matrix](docs/VERIFICATION_MATRIX.md).

## Repository layout

- `cad/` — vat registration jig, carriage platen, grommet, side enclosure, pump, and exploratory flipper.
- `firmware/platformio/` — canonical ESP32-S3 PlatformIO project.
- `firmware/resin_and_vac_webui.ino` — legacy Arduino snapshot; keep synchronized or retire deliberately.
- `scripts/` — KiCad SVG conversion, calibration coupon generation, and SDCP experiments.
- `docs/` — BOM, engineering progress, safety and verification records.

## Safe development workflow

1. Inspect the current branch and working tree.
2. Read [AGENTS.md](AGENTS.md), [progress and handoff](docs/PROGRESS_AND_HANDOFF.md), and the [BOM and wiring notes](docs/BOM_and_Wiring.md).
3. Run local static checks before editing.
4. Use mocks/fixtures for printer-network tests; CI must never contact or control a live printer.
5. Keep printer-control, carriage motion, UV exposure, and double-sided automation disabled until the relevant model-specific and physical safety gates pass.

## Tooling

The Python scripts use Pillow; the printer transport experiment uses Requests and websocket-client. Image conversion also expects an SVG renderer (`rsvg-convert`) and a compatible UVtools CLI. CAD validation uses OpenSCAD. Firmware compilation uses PlatformIO with the configured ESP32-S3 Arduino target.

The exact commands and installed versions must be recorded in CI and handoff notes. The presence of a tool in a developer environment is not evidence that the target hardware works.

## Important limits

- The Mars 5 Ultra's nominal 18 µm pixel pitch is image sampling geometry, not proven PCB line/space capability.
- Dimensions in the initial CAD and BOM are assumptions until measured on the actual printer and recorded with evidence.
- A successful STL render is not a fit test. A firmware build is not a bench test. An SDCP acknowledgement is not proof of print start or completion.
- Use a commercial etchant and its SDS. Do not use or document a homemade HCl / hydrogen-peroxide etchant recipe.
- Resin cure, bake, wash, pigment, etch-resistance, and stripping conditions require manufacturer review and sacrificial-coupon characterization.

## Project records

- [Engineering refinement plan](docs/REVIEW_AND_REFINEMENT_PLAN.md)
- [Verification matrix](docs/VERIFICATION_MATRIX.md)
- [Progress and handoff](docs/PROGRESS_AND_HANDOFF.md)
- [BOM and wiring](docs/BOM_and_Wiring.md)
