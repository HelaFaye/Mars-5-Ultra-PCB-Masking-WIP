# Mars 5 Ultra PCB Station — BOM and Wiring Review

**Status: provisional design record. None of the printer or carriage dimensions in this document are physically confirmed. The current firmware baseline cannot actuate the listed hardware.**

## 1. Dimensional baseline

The archive and PDF use these nominal values:

| Item | Nominal design value | Evidence state |
|---|---:|---|
| Mars 5 Ultra vat outer footprint | 236.0 × 166.7 mm | ASSUMPTION |
| Vat thumbscrew span / slot | 212.0 mm / 6.5 mm | ASSUMPTION |
| LCD active area | 153.36 × 77.76 mm | DOCUMENTED from 8520 × 4320 pixels × 0.018 mm nominal pitch |
| Carriage mounting span | 110 × 54 mm | ASSUMPTION |
| Carriage screw bore | 3.4 mm | ASSUMPTION |
| EVA presser area | 56 × 40 mm | DESIGN CHOICE |
| Hood acrylic wall / corner | 3.2 mm / R14 mm | ASSUMPTION |
| Peristaltic tube | 2 mm ID × 4 mm OD | COMPONENT SPECIFICATION TO CONFIRM |
| Pump bearing | 608ZZ, 8 × 22 × 7 mm | COMPONENT SPECIFICATION |

Measure actual vat, slot, carriage, hood and clearance dimensions before printing fitting parts. Record measurement point, instrument, date and photographs. Do not describe these values as verified until evidence is attached.

The vat-mounted jig and direct-carriage platen are separate fixture concepts. No common board-transfer datum or measured transform connects them. See [Mechanical and Optical Interface Contract](MECHANICAL_OPTICAL_INTERFACE.md); do not combine their nominal origins or use the current geometry as a complete station assembly. The Mars 5 Ultra also has a factory tilt-release mechanism; characterize its moving-vat envelope before attaching fixtures or proposing any supplemental cradle.

## 2. Current electronics concept and firmware state

The supplied BOM lists an ESP32-S3 SuperMini, TMC2209 breakout, NEMA 17 stepper, 5 V diaphragm pump, MOSFET switch, 12 V supply, buck converter, buttons and tubing. These are proposed parts, not a completed electrical design.

The canonical PlatformIO firmware is a **non-actuating compile baseline**. It does not initialize Wi-Fi or a web server; pump, vacuum and servo outputs are held inactive. Local button inputs are not connected to actuator actions. The original networked sketch is archived for historical comparison only and must never be built or flashed.

Current PlatformIO target `esp32-s3-devkitc-1` is a provisional generic ESP32-S3 build target, not confirmation of the exact SuperMini hardware variant. Verify the board revision and choose an accurate build target before hardware qualification.

| Signal / function | GPIO | Current status |
|---|---:|---|
| Stepper STEP | 1 | Assumed assignment; actuator disabled |
| Stepper DIR | 2 | Assumed assignment; actuator disabled |
| Stepper EN | 10 | Assumed active LOW driver; output held HIGH by baseline; **board pull-up R_EN to 3.3 V specified** (section 3.1, not yet built) |
| Small / medium / large / prime buttons | 4, 5, 6, 7 | Input-only placeholders; no actuator action |
| Vacuum output | 8 | Held LOW by baseline |
| Vacuum button | 9 | Input-only placeholder; no actuator action |
| Legacy Z contact, UV sync, grip and flip signals | 11–14 | Not present in canonical firmware; archived/unsupported assignments only |

Do not assume this pin map is valid for every ESP32-S3 SuperMini board revision. Verify the exact board schematic, module and headers. Review strapping behavior and boot-time pin states.

## 3. Electrical design gaps

Before energizing any controller or actuator, specify and verify:

- supply polarity protection and an appropriately rated fuse;
- buck-converter input/output ratings, thermal margin and grounding;
- exact TMC2209 breakout sense resistor, motor rated current and configured current;
- driver cooling and motor stall/overtemperature behavior;
- motor and pump connector pinout, wire gauge and return-current path;
- MOSFET gate threshold at 3.3 V, drain/source orientation and flyback diode orientation;
- pump inductive suppression and supply transients;
- capacitor voltage/ripple/current rating and placement at VMOT;
- physical, normally-closed emergency stop that removes actuator energy;
- USB VBUS / external 5 V power muxing or isolation verified against the actual SuperMini schematic;
- sensor pull-ups, signal conditioning, cable routing and failure behavior;
- the stepper driver EN pull-up specified in section 3.1 (not yet built or bench-verified);
- the module's flash size. Since 2026-12-15 the build targets a 4 MB part (Arduino `default.csv` partitions) and boots on the emulated ESP32-S3FH4R2 SuperMini. An 8 MB build aborts at boot on a 4 MB module. Confirm the physical module marking before flashing.

A series diode on the external buck output does not by itself prove that the USB port cannot back-feed the board's 5 V rail. Confirm the board power topology and test it with current-limited supplies before connecting USB and external power simultaneously.

A generic TMC2209 Vref value is not accepted. Calculate and verify motor current using the exact breakout's Rsense and the driver manufacturer's formula.

## 3.1 Stepper driver EN pull-up — specified 2026-12-15, not built

**Requirement.** The stepper driver must stay disabled from power-on until the firmware deliberately enables it. Firmware cannot cover reset, ROM, bootloader and core start-up, during which GPIO10 is not driven (qemu_esp32, SIMULATED). The EN input therefore needs a board resistor holding it at the disable level.

| Item | Specification | Evidence state |
|---|---|---|
| R_EN | Pull-up from driver EN to the 3.3 V logic rail that also supplies the driver's logic input (VIO) and the ESP32-S3 | DESIGN CHOICE |
| Value | 10 kΩ, 1 %, 0603 or through-hole | DESIGN CHOICE (common logic pull-up; not derived from a measured breakout) |
| Polarity | EN high = driver disabled (active-low enable) | ASSUMPTION: consistent with the existing pin map; confirm against the exact driver datasheet revision and breakout schematic |
| Placement | At the driver breakout's EN pin, so the line is held even with the controller unplugged | DESIGN CHOICE |
| Firmware | `forceSafeOutputs()` latches EN high with `gpio_set_level()` **before** `pinMode(OUTPUT)`, so enabling the output never drives EN low | STATIC-VERIFIED (source order test); SIMULATED (below) |

**Before building, verify:**
1. The exact breakout's schematic. Some breakouts tie EN to ground through a resistor or a solder jumper. A hard jumper must be opened. With a resistor, R_EN and that resistor form a divider: confirm the resulting EN voltage exceeds the driver's V_IH at the actual VIO, from the datasheet (record its revision and page).
2. The power path. Pull up to the rail that powers the driver's VIO. Pulling up to an ESP32 rail that is live while VIO is unpowered can back-feed VIO through the input's protection structure. Confirm this against the board power design (see the USB VBUS item above).
3. On the bench, with motor power (VM) disconnected and a current-limited supply: measure EN at power-on, during the ESP32's reset/boot and with the controller unplugged. EN must stay at or above V_IH throughout. Record instrument, values and date before marking this BENCH-VERIFIED.

**Emulation (SIMULATED, 2026-12-15).** `scripts/qemu_firmware_smoke.py run` models R_EN by default as a qemu_esp32 board pull (`esp32s3.pin-link,pin=10,pull=up`). It requires EN to be high at 0 ns and never low afterwards. With R_EN modelled, the former firmware drove EN low for about 0.94–1.08 ms of emulated time at boot (between `pinMode(OUTPUT)` and `digitalWrite(HIGH)`); the fixed firmware keeps EN high throughout. The model is logical only. It does not represent the resistor value, divider voltages, V_IH, rise times or back-feeding.

## 4. Mechanical / actuator constraints

The factory carriage springs and levelling structure are part of the printer's original mechanical load path. Do not replace them with the proposed rigid spacers until the actual carriage has been measured, the resulting load path and tramming method reviewed, and a reversible test approved.

The flipper is exploratory. Do not enable servo or remote flip controls until a complete pivot/drive/grip assembly, hard stops, position sensing, emergency stop, retention test and collision analysis exist.

## 4.1 Peristaltic pump geometry audit — derived from current CAD only

The current `cad/nema17_peristaltic_pump.scad` is three separate exports, not an assembly model. Its axial dimensions and pin clearance have been named as top-level parameters so the static audit reads them directly. The following values are arithmetic from its nominal parameters, not measured fits or verified pump performance:

| Relationship | Derived nominal result | Interpretation / evidence state |
|---|---:|---|
| Tube nominal ID / OD | 2.0 / 4.0 mm | Component specification to confirm |
| Rotor bearing orbit / OD | 15.5 / 22.0 mm | CAD/component assumptions |
| Stator inner radius | 28.25 mm | `15.5 + 22/2 + 1.75` |
| Bearing outer radial limit | 26.5 mm | `15.5 + 22/2` |
| Roller-to-stator radial gap | 1.75 mm | Nominal geometry; 2.25 mm below 4 mm tube OD and 0.25 mm below the nominal 2 mm lumen |
| Rotor bearing-pin diameter | 7.85 mm | `8.0 - 0.15` mm; nominal diametral clearance 0.15 mm against the stated bearing bore |
| Rotor bearing centre height | 6.0 mm | `2.5 + 7/2` mm in rotor local frame |
| Stator tube-channel centre height | 6.5 mm | `3.0 + 7/2` mm in stator local frame |

The 1.75 mm radial pinch gap implies an intended full tube occlusion, but the squeeze force, tube flattening shape, required motor torque, tube fatigue life, delivered flow and chemical compatibility are unknown. Verify the actual tubing manufacturer's tolerances/material and characterize a sacrificial tube with an isolated hand/bench fixture before designing a motor calibration or dispensing process.

The two part coordinate systems are not assembled in CAD or documented by a transform. In a naive same-origin placement, the rotor plate spans Z=0–2.5 mm while the stator housing retains a nominal 3 mm bottom web outside the Ø23.2 mm central bore; the rotor's three arms extend beyond that central bore. The rotor bearing centre is also 0.5 mm below the stator tube-channel centre in their current local frames. Do not assume these parts can be stacked at the same origin. Define and render the intended stator orientation, shaft entry, rotor axial position, bearing retention, cover position, service access and tube route in a separate assembly model before changing geometry or purchasing/printing parts.

These calculations do not prove an interference-free alternative orientation, a suitable occlusion force, or a qualified pump. No pump, motor or fluid testing has been performed.

## 5. Safety

Keep printer control isolated during electronics commissioning. Use a current-limited bench supply, insulated connections and a physical emergency stop. Never run a pump, motor, servo or vacuum actuator unattended.

Keep UV exposure behind the printer's closed hood. Follow the resin/solvent/etchant SDS and proper disposal requirements. Use a commercial etchant; do not prepare or use a homemade hydrochloric-acid/hydrogen-peroxide mixture.

## 6. Evidence log

Add a dated record for each measured dimension and each bench test. Include photographs, measurement points, meter/caliper model, configuration, raw result and pass criteria. Until then, retain the ASSUMPTION label.


## 4.2 Peristaltic pump axial-envelope follow-up — candidate only

A source-driven calculation script, `scripts/audit_pump_geometry.py`, now reads the named numeric parameters from `cad/nema17_peristaltic_pump.scad` using a deliberately restricted arithmetic evaluator. It evaluates one explicitly labelled orientation hypothesis: invert the stator, put the front cover on its open-face side, and position the rotor so the bearings still span the tube-channel height while the extended bearing pins clear the stator base web.

For the present nominal geometry, the axial constraints produce a candidate rotor Z-offset interval of **0.15–1.10 mm** from the chosen open-face datum. The midpoint, **0.625 mm**, gives:
- 0.625 mm rotor-plate-to-cover clearance;
- 0.475 mm bearing-pin-to-stator-web clearance;
- 0.475 mm axial bearing/channel fit margin;
- 0.875 mm bearing/channel centre misalignment.

This is an arithmetic axial-envelope candidate, not a validated pump assembly. It omits full 3D solid interference, actual bearing/tube bodies and their tolerances, shaft engagement, cover fastening/retention, motor clearance, tube routing, torque, occlusion, flow, fatigue and chemical compatibility. Do not print or drive this candidate. It identifies measurements and CAD work needed before a real assembly can be released.


### Candidate concentric fit and retention checks

The source-driven axial candidate also reports:
- Ø23.2 mm stator center bore around Ø15 mm rotor hub: 4.1 mm nominal radial clearance.
- Ø18 mm front-cover aperture around Ø15 mm rotor hub: 1.5 mm nominal radial clearance.
- Rotor arm-pad extent radius: 21.5 mm versus 9 mm cover-aperture radius, giving 12.5 mm of potential radial capture overlap.
- The calculated axial placement window is 0.95 mm wide; the candidate midpoint sits 0.475 mm from either limiting boundary.

The arm/cover overlap is only a geometric capture possibility. Cover bolt strength, screw length, axial preload, rotor end-play, bearing retention and the actual stator/cover interface remain unverified. The CAD does not currently define a positive rotor axial locator; do not infer safe retention from these clearances.
