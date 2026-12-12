# Mechanical and Optical Interface Contract

**Status:** design baseline only. This document defines coordinate conventions and open interfaces; it does not establish physical dimensions, fit, optical performance, or a qualified process. The project remains experimental / pre-alpha.

## 1. Purpose and disposition

The vat-mounted registration/dispense frame and direct-carriage vacuum platen are separate design concepts. They do not share a demonstrated board datum, mating interface, transfer mechanism, or verified transform into the LCD frame. The external vat-tilt cradle is not designed.

Do not treat these parts as one assembled station or create mating geometry by assuming their nominal origins coincide. The next CAD revision must follow measured interfaces and an explicit board-transfer sequence.

The design intent is to expose a copper-clad board with its copper face toward the vat FEP, using a metered UV-curable film at the copper/FEP interface. This remains an assumption until the actual stack is inspected on the target printer.

## 2. Coordinate frames

All mechanical dimensions are millimetres. These are proposed common conventions; relationships to printer hardware must be measured before fitting parts are released. The image/raster pixel frame is **I**; physical build-platform/carriage frame **P** is reserved for the mechanical constraint model. Earlier drafts used P ambiguously for both.

### LCD active-area frame (L)

- Origin: centre of the active LCD rectangle.
- X+: right when viewed from the operator side.
- Y+: away from the operator.
- Z+: from the LCD toward the vat / carriage.
- Nominal active area: 153.36 × 77.76 mm, derived from 8520 × 4320 pixels at 0.018 mm nominal pitch.
- The 18 µm value is image sampling geometry, not demonstrated PCB feature resolution.

The physical transform between the active LCD rectangle and the vat rim is undocumented. The current vat-jig CAD assumes a centred relationship; measure it rather than inheriting it as fact.

### Image frame (I)

- Origin: upper-left pixel corner of the raster.
- U+: right; V+: down.
- Pixel centres map to the LCD frame as:
  - X = -LCD_width/2 + (u + 0.5) × pixel_pitch
  - Y = +LCD_height/2 - (v + 0.5) × pixel_pitch

Preserve SVG transparency until compositing. The conversion implementation composites transparent pixels onto white rather than rendering them onto black.

### Board frame (B)

- Origin: front-left physical corner of the board in the normal/front-side setup.
- X+: right along the board; Y+: away from the operator.
- The input SVG must be cropped to the exact physical board outline. Its upper-left raster corner maps to the board's far-left corner; its bottom-left raster corner maps to B=(0,0).
- The board front-left corner is located by X/Y offsets from the LCD active area's front-left corner.
- The script requires physical board width and height and rejects a raster whose dimensions do not match them at 0.018 mm/pixel.
- The bottom-side option mirrors X only. This is a software transform hypothesis, not a validated PCB viewing convention.

For a Wb × Hb pixel board raster and front-left offsets Ox, Oy in pixels:

- pixel_x = Ox
- pixel_row = LCD_height_pixels - Oy - Hb

Coordinates are rounded to the nearest pixel using a half-up rule. The pipeline does not stretch, silently crop, or infer centring.

### Existing CAD frames

| Design | Current nominal frame | Missing interface |
|---|---|---|
| mars5_ultra_pcb_jig.scad | Vat footprint and LCD opening centred at model origin; vat-slot centres at ±106 mm X | Measured vat-to-LCD transform, board stops/hold-down, carrier transfer datum |
| mars5_direct_carriage_platen.scad | Four nominal post centres at ±55 mm X and ±27 mm Y | Measured carriage-to-LCD transform, exact post geometry, board datums/envelope and retention |
| mars5_carriage_flipper.scad | Exploratory coordinates derived from nominal platen/post layout | Complete pivot, drive, grip, stops, sensing, guarding and retention; not a working assembly |

The vat-frame origin, carriage-post-pattern origin and LCD centre are not proven coincident. Record transforms between them from physical measurements. Do not use nominal dimensions as fit evidence.

## 3. Proposed exposure cross-section

The following inferred stack is ordered from the light source upward. It is an **ASSUMPTION**, not a measured section:

1. Mars 5 Ultra monochrome LCD / protective optical stack.
2. Vat bottom window and FEP release membrane.
3. Metered UV-curable resist film; 20–35 µm is only the target range from the handoff.
4. Copper face of the PCB, facing the FEP.
5. FR4 substrate.
6. Compliant board support / candidate vacuum platen, contacting the FR4 side.

Before exposure, confirm the actual vat/FEP orientation, whether an intermediate resin layer is present, the side on which resist is deposited, board support, and clearances. Do not use the vat as a chemical processing vessel. Keep resin and solvents contained and away from printer optics and electronics.

A CAD section does not establish the FEP-to-copper gap, film thickness, board flatness, or LCD-to-board optical distance.

## 4. Registration and fixture architecture

### Required board datum scheme

The next board carrier should define a deterministic 3-2-1 registration scheme:

- **Datum A (primary plane):** three support contacts establishing board height and tilt without rocking.
- **Datum B (secondary edge):** two separated contacts establishing in-plane rotation and one translation.
- **Datum C (tertiary edge):** one contact establishing the remaining in-plane translation.
- A compliant clamp or vacuum preload holds the board against A/B/C; it must not define a competing datum or distort the PCB.

Vacuum is a retention/preload subsystem, not the sole XY locator. The current single 20.5 mm suction-cup feature does not define the six constrained degrees of freedom. Its interaction with support contacts, board flex, and FEP peel load must be designed and measured. The separate rigid spring-lockout spacer geometry is export-gated in CAD; an explicit CAD render is not approval to replace the factory springs or alter the carriage load path.

### Unresolved fixture ownership

Choose and document one topology before detailed mating CAD:

1. A removable board carrier stays attached to the carriage through dispense, exposure, and peel. Any vat-rim fixture is a loading/dispense aid and must transfer the board without changing registration.
2. The board remains registered to an independent external fixture throughout exposure. The carriage-mounted platen is not in the board load path, and a separate measured approach/clearance strategy is required.

A hybrid is acceptable only when its board-transfer mechanism and datum preservation are explicitly drawn and verified. The current CAD implements neither complete topology.

### Preliminary fixture topology selection

The preliminary design now selects a board-datum cassette K that remains attached to the PCB from bench loading through exposure. K docks to a reversible adapter A on the original removable build plate P. A bench cradle supports loading, dispensing and inversion; it is not mounted to the vat. The original build-plate handle/connecting-block interface, self-levelling features, carriage springs and factory vat tilt remain unmodified.

This replaces the earlier open choice between a vat-mounted board frame and a direct-carriage platen as the preferred direction for the first manual, single-side demonstrator. It does **not** qualify either old CAD concept or establish the new adapter's fit. The actual build-plate envelope and allowable load remain unknown; A must not be dimensioned or installed until those are measured. The detailed concept and prototype gates are in [Preliminary Fixture Architecture](PRELIMINARY_FIXTURE_ARCHITECTURE.md).

The cassette uses three FR4-side support contacts (Datum A), two contacts on one board edge (Datum B), one contact on the adjacent edge (Datum C), low-force orthogonal preload and positive edge retention in a board-defined keepout. The cassette-to-adapter dock uses its own 3-2-1 interface and positive latch. No vacuum or powered flip mechanism is included in the first prototype. The separate external bench tray in `cad/mars5_pcb_bench_cradle.scad` provides three preliminary gravity-supported pads; K is removed, manually inverted and reseated. It does not positively index or retain K, and it has no printer/vat contact or chemical-process qualification.

The constraint manifest adds frame K and leaves both `K_from_B` and `P_from_K` unset. The composite `P_from_B` relationship is to be checked against their measured composition; the added architecture does not reduce the physical-fit evidence gaps.

## 5. Factory tilt-release mechanism: characterize before adding hardware

The Mars 5 Ultra already has a factory tilt-release mechanism. ELEGOO's product page identifies tilt-release as a model-specific feature and describes it as the mechanism that peels a layer from the release film. An independent review describes the vat tilting after each layer and shows normal/tilted positions; it also notes clearance around the tank for articulation.

Sources:
- ELEGOO, Mars 5 Series / Mars 5 Ultra feature description: https://www.elegoo.com/pages/elegoo-mars-5-series
- 3DWithUs, Mars 5 Ultra review, section “Tilting Vat and Drip Tray”, updated 4 May 2025: https://3dwithus.com/elegoo-mars-5-ultra-review-plug-and-play-printing

This changes the mechanical priority: **do not design or install a second vat hinge/cradle as the default peel mechanism.** First inspect and characterize the OEM motion. The public material confirms that the vat tilts, but does not provide a dimensioned pivot axis, angular travel, force, swept volume, attachment interface, or supported external load. Do not derive those values from marketing images.

Required investigation:
- identify the moving vat subassembly and its pivot/support interfaces without disassembling or forcing the printer;
- determine the full normal-to-release swept envelope, motion direction, clearance gap, and return path from approved observation or documentation;
- determine whether the registration frame, tubing, vacuum lines, board carrier, and any external fixture move with or clear the vat throughout that envelope;
- assess whether the native tilt-release cycle can perform a controlled PCB/FEP peel without changing the OEM load path or exceeding the fixture's retention capability;
- keep printer commands and print-start disabled until Mars 5 Ultra-specific file/protocol behavior and the intended single-layer process are separately verified.

Only consider an external support or cradle if evidence shows that the OEM mechanism cannot meet the process requirement. Any supplemental structure must preserve the factory motion, avoid restraining the vat, include containment and manual recovery, and be reviewed for dynamic clearance. Do not add a powered second tilt axis.

## 6. Vacuum retention failure analysis

A pressure sensor, check valve, and small reservoir are candidates for characterization, not a complete fail-safe design. A check valve cannot compensate for a leaking cup, ruptured hose, disconnected fitting, poor PCB seal, or failed sensor.

Measure minimum pressure differential, leak rate, retention force, board displacement throughout peel, pump-off hold time, reservoir decay, and pressure-loss detection time. Exercise hose disconnect, cup leakage, sensor open/short, pump stall, controller reset, and mains loss. Design a passive catch or other safe response so vacuum loss cannot drop the board into the vat or onto the LCD. Review the effect of the E-stop removing actuator energy.

No pump, vacuum, or motion firmware should be enabled until this response is demonstrated on an isolated bench fixture.

## 7. Exposure-image contract

The conversion script now defines this software convention:

- Transparent SVG pixels are composited onto white.
- Pixels above threshold become white (255, LCD-on); darker pixels become black (0, LCD-off).
- The optional invert flag reverses those states.
- Pixels outside the declared board raster are black (LCD-off).
- The bottom-side option mirrors X in the board frame.
- Board width and height are required; raster dimensions must match them at 0.018 mm/pixel.

This makes transparency and placement deterministic, but does **not** decide which regions of the selected resist should cure. Correct polarity, KiCad plot layers, bottom-side transform, exposure dose, feature bias, and .goo validity remain unqualified. Confirm them with an oriented calibration coupon and measured sacrificial-board results.

Example invocation:

    python scripts/kicad_to_mars5_goo.py copper_mask.svg --board-width-mm 40 --board-height-mm 30 --offset-x 12 --offset-y 8

The example does not recommend exposure polarity. Inspect the generated file with a known-good UVtools build before any printer operation. The uploader remains local-only and print start is disabled.

## 8. Required metrology and acceptance gates

Before releasing mating CAD, record dated measurements for active LCD area and centre; vat footprint, slots, rim height, FEP plane and vat-to-LCD transform; carriage post centres/diameters/heights/spring geometry and carriage-to-LCD transform; hood/cable clearances; board thickness, outline, flatness, support points, datum repeatability, and board-to-image fiducial error.

Each record must include instrument, method, raw values, units, resolution or uncertainty, photographs, date, and operator. No physical measurement record is present in the current repository.

Use sacrificial coupons to measure registration error, exposed polarity, edge/feature bias, dose, adhesion, etch resistance, and stripping. Independently measure board movement, peel force, vacuum decay, and fault response. CAD renders, static image tests, and CI do not satisfy these physical gates.


## 9. References and source scope

- ELEGOO's official product/series page lists 8520 × 4320 resolution, 18 µm XY resolution, 405 nm source, and the Mars 5 Ultra tilt-release feature: https://www.elegoo.com/pages/elegoo-mars-5-series
- ELEGOO Mars 5 Ultra product specification: https://www.elegoo.com/products/mars-5-ultra-9k-7inch-monochrome-lcd-resin-3d-printer
- Independent mechanical review documenting vat tilt during release and clearance around the vat: https://3dwithus.com/elegoo-mars-5-ultra-review-plug-and-play-printing

The manufacturer feature description is authoritative for the existence of tilt-release and optical specifications. The independent review is supporting evidence for visible motion behavior, not a replacement for a manufacturer mechanical drawing. Neither source establishes the exact motion envelope or external-fixture loads.

## 10. Constraint-grade printer reference model

The goal is to verify physical fit, clearances, registration and motion envelopes against the actual Mars 5 Ultra—not to recreate every cosmetic surface. See [PRINTER_CONSTRAINT_EVIDENCE.md](PRINTER_CONSTRAINT_EVIDENCE.md) for the source register, interface frames, measurement plan and acceptance method.

Manufacturer external dimensions and LCD specifications establish only global limits. They do not prove that the LCD, vat rim/FEP, build plate, carriage or chassis share origins or centres. Official service photos establish component hierarchy and some fastener counts, not mounting coordinates. The OEM tilt feature is documented, but its pivot and swept envelope remain unknown.

Do not create mating geometry from a whole-printer bounding box, an aftermarket vat STL, or a ventilation adapter STEP. The next useful assembly is a lightweight constraint model with independent C/L/V/Z/P/B frames and explicit unknown transforms. Populate those transforms from measured datums; a fit check must fail closed while a required transform or tolerance is unknown.


## 11. Constraint reference-model skeleton

The repository now contains a non-fabrication reference scaffold:
- cad/mars5_ultra_constraint_model.json: manufacturer-published values, explicit local frame definitions, null printer-relative transforms, missing geometry/motion inputs, and current CAD assumptions separated by evidence class;
- cad/mars5_ultra_constraint_reference.scad: three independently exported local-coordinate reference markers (external envelope, nominal LCD active area, nominal build volume);
- scripts/validate_printer_constraints.py: manifest consistency and fit-input completeness preflight.

The three SCAD exports are REFERENCE-ONLY and are not assembled together. The validator's default audit does not claim fit. Its --check-fit-inputs mode returns a blocked result while required evidence is absent. Even a complete input manifest will not produce a fit result until a separate collision/tolerance solver has been implemented and validated.

The manual's quick-release handle procedure informs the P-frame interface concept; it does not give mating dimensions. The approximately 4.6 mm Z-motor/rear-cover service diagnostic is not used as a CAD datum or tolerance. See docs/PRINTER_CONSTRAINT_EVIDENCE.md for source URLs and warranty/service limits.


### Physical datum frames versus plotting frames

The reference SCAD's external bounding-box origin is a local display convention (E), not the physical chassis frame C. The calculated LCD outline uses L0, not the measured active-area frame L. The nominal build-volume marker uses independent frame BV. No transforms between E/L0/BV and physical C/L/V/Z/P/B are inferred. Keep the chassis datum C unselected until reproducible physical datum features are identified.
