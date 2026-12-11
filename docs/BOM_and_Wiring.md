# Mars 5 Ultra PCB Station — BOM and Wiring Review

**Status: provisional design record. None of the printer or carriage dimensions in this document are physically confirmed.**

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

## 2. Current electronics concept

The supplied firmware/BOM lists an ESP32-S3 SuperMini, TMC2209 breakout, NEMA 17 stepper, 5 V diaphragm pump, MOSFET switch, 12 V supply, buck converter, buttons and tubing. These are proposed parts, not a completed electrical design.

The pin map currently present in source is:

| Function | GPIO | Notes |
|---|---:|---|
| Stepper STEP | 1 | Verify actual board and wiring |
| Stepper DIR | 2 | Verify actual board and wiring |
| Stepper EN | 10 | Active-level must be confirmed in firmware and driver |
| Buttons | 4, 5, 6, 7, 9 | Active LOW in source; add debounce/edge handling |
| Vacuum MOSFET | 8 | Requires verified gate drive and flyback topology |
| Z contact input | 11 | Sensor, conditioning and fail state are unspecified |
| UV sync input | 12 | Sensor/photodiode circuit and optical validation are unspecified |
| Grip servo | 13 | Flipper is not qualified |
| Flip servo | 14 | Flipper is not qualified |

Do not assume this pin map is valid for every ESP32-S3 SuperMini board revision. Verify the exact board schematic, module and headers. Review strapping behavior and boot-time pin states.

## 3. Electrical design gaps

Before energizing the complete controller, specify and verify:

- supply polarity protection and an appropriately rated fuse;
- buck-converter input/output ratings, thermal margin and grounding;
- exact TMC2209 breakout sense resistor, motor rated current and configured current;
- driver cooling and motor stall/overtemperature behavior;
- motor and pump connector pinout, wire gauge and return-current path;
- MOSFET gate threshold at 3.3 V, drain/source orientation and flyback diode orientation;
- pump inductive suppression and supply transients;
- capacitor voltage/ripple/current rating and placement at VMOT;
- physical emergency stop that removes actuator energy;
- USB VBUS / external 5 V power muxing or isolation verified against the actual SuperMini schematic;
- sensor pull-ups, signal conditioning, cable routing and failure behavior.

A series diode on the external buck output does not by itself prove that the USB port cannot back-feed the board's 5 V rail. Confirm the board power topology and test it with current-limited supplies before connecting USB and external power simultaneously.

A generic TMC2209 Vref value is not accepted. Calculate and verify motor current using the exact breakout's Rsense and the driver manufacturer's formula.

## 4. Mechanical/actuator constraints

The factory carriage springs and levelling structure are part of the printer's original mechanical load path. Do not replace them with the proposed rigid spacers until the actual carriage has been measured, the resulting load path and tramming method reviewed, and a reversible test approved.

The flipper is exploratory. Do not enable servo or remote flip controls until a complete pivot/drive/grip assembly, hard stops, position sensing, emergency stop, retention test and collision analysis exist.

## 5. Safety

Keep printer control isolated during electronics commissioning. Use a current-limited bench supply, insulated connections and a physical emergency stop. Never run a pump, motor, servo or vacuum actuator unattended.

Keep UV exposure behind the printer's closed hood. Follow the resin/solvent/etchant SDS and proper disposal requirements. Use a commercial etchant; do not prepare or use a homemade hydrochloric-acid/hydrogen-peroxide mixture.

## 6. Evidence log

Add a dated record for each measured dimension and each bench test. Include photographs, measurement points, meter/caliper model, configuration, raw result and pass criteria. Until then, retain the ASSUMPTION label.
