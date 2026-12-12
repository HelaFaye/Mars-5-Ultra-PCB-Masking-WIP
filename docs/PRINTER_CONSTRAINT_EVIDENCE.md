# Mars 5 Ultra constraint-evidence register

**Purpose:** establish evidence sufficient to verify the physical constraints of the PCB masking station against the actual ELEGOO Mars 5 Ultra. This is not a visual recreation project and is not a printer-qualified CAD model.

**Review date:** 2026-12-11  
**Target identity:** ELEGOO Mars 5 Ultra (do not silently substitute Mars 5, Mars 4 Ultra, or Saturn 4 Ultra geometry).  
**Current evidence state:** public specification and service-source review only. No printer disassembly, physical measurements, downloaded third-party CAD import, or fit test was performed for this survey.

## 1. What the available sources actually establish

| Quantity or feature | Published evidence | Permitted use | Not established |
|---|---|---|---|
| Printer external envelope | 260 × 268 × 451.5 mm; ELEGOO product page | A conservative overall bounding-box check, with the publisher's length/width/height order retained | Panel profiles, radii, feet, rear protrusions, removable-cover clearance, internal chassis datum or mounting surfaces |
| Build volume | 153.36 × 77.76 × 165 mm | Nominal maximum print-volume envelope | Physical build-plate outline, vat opening, vat rim, LCD glass outline, carriage footprint or fixture mounting area |
| LCD resolution | 8520 × 4320 pixels; 18 µm nominal XY resolution | Pixel-to-nominal-active-area calculations and raster mapping | Glass outer dimensions, active-area edge location relative to frame, optical distortion, local pixel pitch variation, LCD-to-vat position |
| Nominal LCD active area | 153.36 × 77.76 mm, derived from pixel count × 0.018 mm | Software/image-frame scale and an initial 2D nominal bound | Measured active-area dimensions, squareness, centring, actual exposed border, optical projection or registration |
| Z-axis accuracy | Manufacturer lists 0.02 mm | Record as a published printer performance specification | Mechanical assembly tolerance, rail straightness, carriage angular error, repeatability under external load or a permissible fixture clearance |
| Tilt-release | ELEGOO identifies it as a Mars 5 Ultra feature | Establish that the OEM vat-release motion exists and must be preserved | Pivot-axis coordinates, angle, linkage dimensions, motion law, full swept envelope, speed profile, forces, bearing loads or permissible external loads |
| Z-axis service topology | Official spring-replacement guide | Identify part relationships, service sequence, fastener counts, sensor/cable keep-outs and assembly dependencies | Hole coordinates, fastener thread/length, locating diameters, rail datum, shaft dimensions, preload or production tolerances |

**Critical distinction:** the 153.36 × 77.76 mm build-volume XY dimensions numerically match the LCD active-area estimate, but that does not prove that the vat opening, FEP, LCD glass, build plate, or carriage share the same centre or edges. Those are independent interfaces until measured.

Likewise, the manufacturer-reported 0.02 mm Z-axis accuracy is not a mechanical tolerance that can be allocated to our fixture or used as a clearance budget.

## 2. Primary sources and evidence quality

### Manufacturer specification

**ELEGOO Mars 5 Ultra product page**  
https://www.elegoo.com/products/mars-5-ultra-9k-7inch-monochrome-lcd-resin-3d-printer

The currently published specification identifies:
- external dimensions: 260 × 268 × 451.5 mm;
- build volume: 153.36 × 77.76 × 165 mm;
- XY resolution: 18 µm and LCD resolution 8520 × 4320;
- Z-axis accuracy: 0.02 mm;
- 7-inch 9K monochrome LCD;
- tilt-release technology.

Use as manufacturer-published envelope/performance data. The page does not include a dimensioned mechanical drawing set or native printer CAD.

### Manufacturer service index

**ELEGOO Mars 5 Ultra Wiki**  
https://wiki.elegoo.com/en/mars/mars-5-ultra

The model-specific service index lists LCD replacement, release-film replacement, motherboard, UV light panel, camera, X/Z limit switches, lead-screw nut and motor, fan and spring replacement guides. It is the authoritative starting index for service topology. The individual photo procedures are not dimensioned engineering drawings.

### Manufacturer Z-axis / spring-cable procedure

**ELEGOO spring replacement guide (Chinese-language official Wiki page)**  
https://wiki.elegoo.com/zh/mars/mars-5-u-the-spring-replacement

The procedure shows/identifies:
- seven rear-cover fasteners;
- four Z-axis vibration-damper fasteners;
- two lead-screw-nut fasteners;
- two Z-axis limit-switch fasteners;
- four cantilever-connector fasteners;
- four cantilever-to-slider fasteners;
- the spring cable routed through the lead screw;
- the mechanical sensor cable and its orientation toward the LCD;
- the lead-screw nut and cantilever relationship;
- the order in which the cantilever, front cross-member, handle/cover, nut, damper, switch and cable are removed and reinstalled.

**Do not misuse its temporary 10 mm instruction:** during reassembly the guide initially places the lead-screw nut about 1 cm from the screw top to prepare for re-alignment. It later lowers the Z-axis, aligns the nut to the cantilever, and tightens the nut fasteners after positioning. The temporary 10 mm setup is not an OEM final datum, not an assembled Z-height, and not a CAD dimension.

The guide's hex-key sizes are tool sizes, not proof of screw thread diameter or pitch. Fastener counts are not a substitute for hole-centre coordinates.

### Independent teardown / visual reference

**Geek Detour — Mars 5 Ultra teardown/review**  
https://www.youtube.com/watch?v=kZwuVJ2BUlg

Useful for qualitative component hierarchy and visible motion. It is not a dimensioned drawing. Do not scale the video image to obtain pivot positions or clearances unless the view is calibrated against known dimensions and the result is still labelled photo-derived with uncertainty.

### Community native-CAD candidate: ventilation adapter

**Falloue — Elegoo Mars 5 Ultra ventilation system (Printables-origin listing)**  
https://polyzon.org/model/printables/pr-997254

The indexed listing reports:
- format: STEP;
- 60 mm exhaust connection;
- 50 × 50 mm fan-hole spacing;
- 65 × 65 mm housing attachment spacing;
- CC-BY-NC-SA license as reported by the index;
- published 2024-09-05.

This is an external ventilation adapter, **not** the printer chassis or a complete printer assembly. Its mounting pattern is third-party design data, not an ELEGOO datum. Obtain the original file from its source, verify its current license and attribution, inspect units/origin/solids and verify the pattern on the actual housing before using it for a local adapter. The 65 mm pattern must not be generalized to unrelated enclosure features.

### Community model index and STL accessories

**Polyzon Mars 5 Ultra model collection**  
https://polyzon.org/en/m/elegoo-mars-5-ultra

The indexed collection contains 48 accessory models across several platforms: covers, vat lids, drip trays, ventilation adapters, handles, plate holders, vat accessories and fixtures. The index explicitly says it does not verify model official status, safety, fitness, price or license. It is a discovery index, not a source of verified printer geometry.

**Aftermarket mini vat/plate STL listing**  
https://cults3d.com/en/3d-model/tool/elegoo-mars-5-ultra-mini-vat-yohannajeong

This is an aftermarket mini-vat/plate design with STL/PDF content, not factory vat CAD. Its model envelope may be useful for comparing that aftermarket component only. It must not define the factory vat outline, mounting slots, pivot or FEP plane.

### Search result: whole-printer model

No complete Mars 5 Ultra / TL4832 printer assembly in native CAD (STEP, SLDASM, F3D, FCStd or comparable) or manufacturer dimensioned drawing package was located in this targeted public-source survey. This is a search gap, not proof that a private/support CAD package does not exist. An indexed "Mars 5 Heater Plate" result is for the non-Ultra Mars 5 and is excluded from the Mars 5 Ultra reference model unless compatibility is demonstrated.

## 3. The constraint-grade reference assembly we need

The assembly should be built around measured functional interfaces, not complete cosmetic surfaces. Use separate coordinate frames and keep each transform in a controlled interface table.

| Frame | Origin and axes to establish | Main constraint relationships |
|---|---|---|
| C — chassis | A reproducible chassis datum plane and two perpendicular datum features; choose only after inspecting the real unit | External envelope, base, side/rear panels, service openings and foot/support locations |
| L — LCD | Centre of measured active area; X right and Y toward rear as viewed from operator; Z normal from LCD toward vat | Active-area dimensions, glass boundary, LCD-to-vat transform, optical plane |
| V — vat | Measured vat/rim datums plus independently identified OEM pivot axis | Vat mounting, FEP plane, tilt position parameter, swept volume and LCD clearance |
| Z — Z-axis | Measured rail/guide datum and lead-screw axis | Rail straightness, screw parallelism, slider travel, limit positions and cable keep-outs |
| P — build platform/carriage | Actual quick-release mating face and platform contact plane | Coupling, leveling/sensor stack, platform plane, travel and tilt interference |
| B — PCB | Datum A support plane, B edge, C edge | Board thickness, flatness, locating contacts, clamp/vacuum preload and image registration |

The model should store transforms explicitly, e.g. C→L, C→V(q), C→Z(z), Z→P and P→B. Until a transform is measured, it is unknown; do not make two model origins coincide merely to get a visually assembled scene.

The first useful CAD deliverable is a reference assembly with:
- only source-supported geometry for the external envelope and nominal LCD/build-volume limits;
- separate lightweight interface bodies for measured surfaces and hole patterns;
- separate moving bodies for vat and Z-axis motion;
- explicit unknown transform parameters that fail closed when a constraint check is requested;
- no fabricated cosmetic panel detail or invented internal mounting geometry.

## 4. Physical constraints and required evidence

| Constraint to verify | Online evidence currently available | Additional evidence needed before a CAD pass |
|---|---|---|
| PCB fixture inside printer envelope | Manufacturer overall dimensions | Actual external obstructions, cover swing/removal, cable and service clearances |
| LCD-to-vat registration | LCD pixel resolution/nominal active area; OEM tilt exists | Measured LCD active-area boundary, glass edge, vat/FEP plane and complete L↔V transform |
| Vat attachment / clearance | Service/product images and third-party accessory STLs | Factory vat body/slot/rim dimensions, fastener locations, FEP plane and installation/removal path |
| Tilt-release swept clearance | OEM feature confirmation and teardown visuals | Pivot axis, angular travel, position path, full swept envelope, repeatability and external load limits |
| Z-axis and carriage fit | Official repair topology and fastener counts | Rail/slider datum, lead-screw axis, travel, carriage face, hole centres, thread engagement and runout |
| Build-platform coupling | User manual identifies the connector/handle sequence | Actual coupling geometry, insertion/removal path, locked-state retention and repeatability |
| Vacuum platen / spring interface | Service guide identifies spring, cantilever and connector topology | Actual spring free/installed geometry, post coordinates, contact heights, load path, sensor interface and tramming effects |
| Tubing/cable routing | Service guide shows spring-cable routing | Full dynamic keep-out throughout vat tilt and Z travel; bend radius and strain relief for each chosen tube/cable |
| Exposure plane and PCB flatness | Manufacturer LCD pixel geometry | Measured LCD/FEP/board planes, board flatness, film thickness and normal-distance map |

## 5. Measurement and CAD verification protocol

1. **Establish the physical datum scheme first.** Select stable chassis datums and record how they are physically identified. Do not assume cosmetic plastic edges are square, flat or structural.
2. **Measure each interface in its own frame.** Record raw coordinates for the LCD active rectangle, vat rim/FEP plane, vat mounting points, pivot, rail, lead screw, slider, platform coupling and board contacts. Do not infer one frame from another.
3. **Capture both scalar dimensions and point locations.** Hole diameters alone do not establish a mounting pattern. Record hole centres, axes, planes, counterbores, fastener access and mating-face orientation.
4. **Record measurement provenance.** Each value needs source/model identity, date, instrument, calibration status, method, units, resolution, repeated readings, uncertainty, operator and photographs. Preserve original images and measurement notes.
5. **Treat photographs/photogrammetry as supporting evidence.** Use a calibrated scale/target and camera calibration; report the reconstruction uncertainty. Photo-derived geometry cannot silently become a measured mating surface.
6. **Model dynamic constraints.** Parameterize Z travel and OEM vat position. Check the complete swept volume of vat, build plate, PCB fixture, supports, hoses and cables; checking only the normal and tilted endpoints can miss collisions.
7. **Apply a tolerance stack.** For each interface, calculate worst-case remaining clearance from nominal geometry, component dimensional/position tolerances and measurement uncertainty. Do not substitute the printer's published Z-axis accuracy for those tolerance terms.
8. **Check more than solid collision.** Verify screw/tool access, insertion/removal path, preload/load path, spring compression, board deflection, sensor/cable keep-outs and a safe passive state after loss of vacuum or power.
9. **Define acceptance margins per interface.** Do not invent a universal clearance threshold. Derive the requirement from the fastener, material, movement, load and measurement uncertainty applicable to that interface.
10. **Preserve traceability.** Every CAD parameter should identify its source and evidence class. A change to a measured value should point to the measurement record; a manufacturer-derived value should point to the exact product/document revision.

Suggested conservative arithmetic for one scalar clearance is:

    C_worst = C_nominal - sum(T_dimensional) - sum(T_position) - U_measurement

Use this only when the terms are independent, bounded worst-case contributors and are expressed in the same direction. For statistical tolerance analysis, document distributions and correlations separately rather than quietly mixing RSS and worst-case values.

### Evidence labels

- MANUFACTURER-DOCUMENTED: published by ELEGOO for the exact Mars 5 Ultra model.
- THIRD-PARTY-MODEL: a community CAD/STL file; the model's claimed compatibility and license remain separate checks.
- PHOTO-INFERRED: approximate geometry reconstructed from photos/video; never a qualified mating surface.
- MEASURED: physically measured on the target printer with raw evidence, instrument and uncertainty.
- STATIC-VERIFIED: the model/constraint check ran against the documented geometry.
- BENCH-VERIFIED: verified on an isolated external fixture or component.
- PRINTER-VERIFIED: verified on the actual Mars 5 Ultra with documented setup and safe test method.

Never promote evidence labels merely because a CAD render or OpenSCAD export succeeds.

## 6. Priority order for this project

1. Establish L↔V and L↔P relationships: LCD active area, FEP plane, vat rim and actual carriage/platform interface. These determine whether the PCB exposure/registration concepts can physically work.
2. Characterize OEM tilt and Z swept envelopes before designing a vat cradle, flipper or any attached hose/cable route.
3. Measure the spring/cantilever/post/load path before any platen or spring-lockout geometry is used.
4. Establish a 3-2-1 board datum and measure board-to-image fiducial registration.
5. Only then update the functional CAD for the PCB jig, platen, enclosure and flipper. Keep the current nominal models explicitly unqualified until those transforms are established.

No physical disassembly or printer actuation is authorized by this document. The official service procedure is evidence about component relationships, not an instruction to perform a teardown.
