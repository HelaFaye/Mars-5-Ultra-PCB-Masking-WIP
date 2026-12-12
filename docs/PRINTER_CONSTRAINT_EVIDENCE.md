# Mars 5 Ultra constraint-evidence register

**Purpose:** establish evidence sufficient to verify the physical constraints of the PCB masking station against the actual ELEGOO Mars 5 Ultra. This is not a visual recreation project and is not a printer-qualified CAD model.

**Review date:** 2026-12-12  
**Target identity:** ELEGOO Mars 5 Ultra (do not silently substitute Mars 5, Mars 4 Ultra, or Saturn 4 Ultra geometry).  
**Current evidence state:** public specification/service-source review plus inspection of a user-supplied third-party accessory STEP file. No printer disassembly, physical measurements, or fit test was performed.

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

### Build-plate-specific public-source review — 2026-12-11

**ELEGOO Mars 5 Series Build Plate product page**  
https://us.elegoo.com/products/mars-5-series-build-plate

The official replacement-part page says the plate is compatible with Mars 5 and Mars 5 Ultra, is aluminum alloy, has an integrated levelling mechanism, and uses a quick-release design. Its product imagery is qualitative only. The page provides no plate outline, thickness, underside profile, connecting-block mating dimensions, latch geometry, fastener pattern, tolerances, or native CAD.

**ELEGOO Mars 5 Ultra User Manual, V2, page 10 (Test Printing)**  
https://download.elegoo.com/04%20LCD%20Printer/22%20Mars%205%20Ultra/ELEGOO%20MARS%205%20Ultra%20User%20Manual%20Version-Multilingual-20240504-V2.pdf

The manual states that the build plate is inserted into the connecting block and secured by pressing down the handle; it describes the plate as self-levelling. This confirms the functional interface hierarchy: removable build plate P, separate connecting block, and handle retention. It does not dimension any of those mating surfaces.

**Third-party CAD lead — wash-station adapter, not printer geometry**  
https://marathon-os.com/library/adapter-for-elegoo-mars-5-ultra-build-pl-698b29c699a90c39ea555637

The listing describes a STEP assembly intended to hold the Mars 5 Ultra build plate in an Elegoo Mercury X washing machine. Its reported model bounding box is 53.34 × 26.50 × 68.58 mm, with 101 solids. These values describe that adapter model, not the factory build plate. The listing warns that the files may not be accurate or production-ready. A live browser check found that the nominally free STEP download opens a login/signup gate and did not expose an unrestricted URL.

**User-supplied STEP import inspection — 2026-12-12:** the user subsequently supplied `698b29c699a90c39ea555637.step`, which was imported locally and inspected; it is not committed to this repository. SHA-256: `93e12751b74b814f10358b9772f7429dca492fa9196021df7e1557057774357f` (5,935,936 bytes). The STEP header identifies a FreeCAD model written by Open CASCADE 7.6, but its product label is the generic `Open CASCADE STEP translator 7.6 1`, not a controlled part number or factory drawing identifier. The imported shape is valid and contains 101 solids, 3,605 faces, 8,901 edges and 5,600 vertices; its imported X/Y/Z extents are 53.34 × 26.50 × 68.58 mm. The extents and solid count agree with the listing metadata. This corroborates the advertised wash-station accessory assembly geometry—not the OEM build plate, connector block, or a printer-side interface. The file is not stored in the repository; its hash is retained for provenance.

The public drawing schedule is a derivative of the wash-adapter CAD and does not change that scope.

**Disposition:** no factory plate outline, plate thickness, underside contact map, insertion profile, connecting-block geometry, handle/latch dimensions, self-levelling mechanism geometry, or tolerance data were found. Do not use product images as scaled drawings, the wash-adapter envelope, or the imported wash-adapter STEP features as factory-plate dimensions. Keep factory_build_plate_coupling and preliminary_carrier_and_docking_adapter blocked, keep P_from_K unset, and request a controlled, dimensioned drawing/native CAD from ELEGOO using the exact model identity and the existing BUILD PLATE KIT 001502 catalogue cross-reference. This search gap does not prove that ELEGOO has no private service CAD package.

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
| Build-platform coupling | Official V2 manual identifies insertion into a separate connecting block and handle locking; official replacement listing confirms aluminum-alloy, self-levelling, quick-release plate | Actual plate outline/thickness, insertion profile, connector and handle geometry, lock retention, levelling stack, dimensions/tolerances and insertion/removal path |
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


## 7. Existing CAD assumptions to measure before changing mating geometry

The live functional CAD contains the following nominal values. These are not manufacturer dimensions and are not measured on the target printer. Exact source blob IDs are included to keep the audit tied to the inspected source revision.

| CAD source / blob | Current nominal values | Required physical evidence |
|---|---|---|
| cad/mars5_ultra_pcb_jig.scad (51d08c0156d0deee490ffcd8a18c1fd164dd06f6) | vat_outer_x=236.0 mm; vat_outer_y=166.7 mm; thumbscrew_dist_x=212.0 mm; thumbscrew_slot_d=6.5 mm | ASSUMPTION: vat outline, slot pitch/shape, slot-to-LCD transform and rim height. |
| cad/mars5_direct_carriage_platen.scad (5cf6ea8c0c931f252472c9205cf6dcb3efb0a77f) | bolt_span_x=110.0 mm; bolt_span_y=54.0 mm; screw_hole_d=3.4 mm; spring_pocket_d=9.5 mm; lockout_spacer_h=12.0 mm; platen standoff=6.0 mm | ASSUMPTION: four actual carriage centres, hole/thread type, support-plane height, spring seats and preload. |
| cad/mars5_carriage_flipper.scad (3f902afbb2168e66e9aa98a57494513a0b04bfad) | inherits 110 × 54 mm nominal pattern; PCB nominal 70 × 50 mm; pivot and jaw placement are derived from those assumptions | EXPLORATORY: pivot/drive/mounting and full swept envelope are not qualified. |
| cad/mars5_side_station_enclosure.scad (b89edf07ab6742c9448bfb72d07ec8a67098f556) | box envelope 118 × 82 × 96 mm; external pod projection and NEMA17 interface are separately parameterized | ASSUMPTION: available exterior volume, service access, attachment and hose/cable routing. |

### Measurement sequence tied to the actual designs

1. **Vat jig first:** measure the factory vat outer bounds, the two mounting-slot centre coordinates and complete slot geometry relative to the vat centre/rim. Then measure the vat rim/FEP plane relative to the LCD active-area centre and plane. The source model's ±106 mm slot coordinates and 236 × 166.7 mm envelope remain assumptions until these are measured.
2. **Carriage platen second:** measure the four actual post/bolt centres as XY coordinates in a common carriage frame; identify whether each is threaded or clearance, thread/pitch, countersink/counterbore, usable engagement, post height, spring pocket, installed spring height and adjustment range. Then measure the carriage plane and transform it to the LCD frame. Do not infer an M4 interface from the current Ø3.4 mm hole assumption or from the hex-key size in a service guide.
3. **Flipper only after carriage:** verify that same post pattern and the actual board/fixture envelope. Obtain the complete vat and Z-axis swept volume before checking the gripper. The current flipper inherits the assumed platen pattern and has a previously identified disconnected 39 mm X gap; neither a new pivot nor a guessed bridge is justified by the online sources.
4. **Side enclosure separately:** measure available side volume, panel clearances, external support/attachment features, access to service screws, airflow, cable exits and hose bend radius. Its current 118 × 82 × 96 mm box is a design envelope, not a demonstrated printer-side mounting location.

A source value is promoted to MEASURED only after the raw physical measurement record is linked. Do not use a community accessory's mounting pattern as a substitute for any of these factory interfaces.


## 7. Constraint-reference implementation boundary

The first reference scaffold is deliberately incomplete and separates published geometry from physical printer geometry.

### Published reference data represented

- Manufacturer external envelope: 260 × 268 × 451.5 mm. This is a bounding box only; it does not define any chassis surface, panel profile, mounting point or service keep-out.
- Nominal build volume: 153.36 × 77.76 × 165 mm. This is not the measured vat, FEP, LCD-glass or build-plate outline.
- LCD raster: 8520 × 4320 pixels at nominal 0.018 mm pitch, giving a calculated 153.36 × 77.76 mm nominal active area. The equality between this calculation and the build-volume XY values does not establish alignment or concentricity.
- Published Z-axis accuracy: 0.02 mm. This is a performance statement, not an assembly tolerance or fixture-clearance budget.
- Tilt-release: feature existence is documented; the pivot, motion path, angular travel, swept envelope, loads and clearances remain unknown.
- Build-plate interface: official documentation describes a self-levelling plate inserted into a connecting block and locked with a handle. The interface topology is documented; its dimensions and retention loads are not.

### Service diagnostic kept out of the CAD datum system

ELEGOO's troubleshooting page gives an approximately 4.6 mm lead-screw-to-rear-cover distance as a diagnostic check for a potentially loose Z-motor mount:
https://wiki.elegoo.com/en/mars/mars-5-ultra/z-motor-not-rotating-or-stuttering

The JSON manifest records this as MANUFACTURER_SERVICE_DIAGNOSTIC_ONLY. It must not be used as an assembly nominal, tolerance, datum, or required fixture clearance.

### Implemented reference files

- cad/mars5_ultra_constraint_model.json: exact-model identity, published values, C/L/V/Z/P/B frame definitions, null printer-relative transforms, missing geometry/motion inputs, and current functional CAD assumptions.
- cad/mars5_ultra_constraint_reference.scad: three independent local-coordinate exports for external envelope, nominal LCD active area and build volume. They are not assembled together.
- scripts/validate_printer_constraints.py: checks manifest integrity and reports missing fit inputs. Its optional --check-fit-inputs mode exits 2 while required evidence is missing.
- The existing OpenSCAD validator classifies all three new exports as REFERENCE-ONLY, not fabrication PASS.

This is not a whole-printer geometry model and does not calculate collision or tolerance results. The collision solver is explicitly NOT_IMPLEMENTED. A successful manifest audit verifies source-data consistency only; it does not establish physical fit.

### Service and warranty boundary

The V4 user manual warns against user disassembly or modification and notes possible warranty impact. Prefer non-destructive external metrology, official service documentation, or a request to ELEGOO for dimensional drawings. Do not open the printer solely to populate the manifest. Any internal service-level measurement requires an appropriate service decision and the owner's explicit decision about warranty implications.


### Local plotting frames are not physical printer datums

The three reference exports use separate local plotting frames:
- E: manufacturer external-envelope bounding box, with its origin at a convenient lower corner solely for display;
- L0: nominal raster-derived LCD active-area outline, centred at its nominal origin;
- BV: nominal build-volume envelope, centred in XY at its base.

These are not the physical C (chassis) or L (measured LCD) frames. No transform among E, L0, BV, C, L, V, Z, P or B is defined by matching dimensions or by the OpenSCAD default origins. The physical C datum is intentionally still unselected.


## 8. Additional manufacturer service-topology evidence — 2026-12-11

A further pass over ELEGOO's model-specific parts and service pages adds useful interface topology. These sources improve identification of components and service relationships; none supplies dimensioned mating geometry, a physical datum scheme or printer-relative transforms.

### Original resin tank and release-film frame

**ELEGOO replacement metal resin tank, Mars 5 Ultra**  
https://us.elegoo.com/collections/3d-printing/products/metal-resin-tank-for-mars-5-ultra

The product listing identifies this as the original tank for Mars 5 Ultra, describes an aluminum-alloy body and an FEP release liner pre-installed, and says the tank is fastened securely and replaced using hex keys. The manufacturer also distinguishes it from the non-Ultra Mars 5 tank. This is exact-model/product-identity evidence, not a dimensional drawing.

**ELEGOO release-film-kit replacement guide**  
https://wiki.elegoo.com/en/mars/mars-5-u-how-to-replace-the-release-film-kit

The service images show the inner release-film/frame assembly as a removable part and depict two side hand knobs on the tank assembly. Keep the internal film-frame clamp/retention features distinct from the vat-to-printer attachment. Neither the product page nor this photo procedure publishes the vat planform, flange/rim profile, mounting-slot centres, screw/boss coordinates, FEP plane height or LCD-to-FEP transform.

### Build-plate quick-release, leveling and Z service interfaces

**ELEGOO manual leveling tutorial**  
https://wiki.elegoo.com/en/mars/mars-5-u-manual-leveling-tutorial

**ELEGOO spring replacement guide**  
https://wiki.elegoo.com/zh/mars/mars-5-u-the-spring-replacement

**ELEGOO lead-screw-nut replacement guide**  
https://wiki.elegoo.com/zh/mars/mars-5-ultra-replace-lead-screw-nut

Together with the user manual and replacement build-plate listing, these identify the functional quick-release: the plate is inserted into a connecting block and secured by a handle, with self-levelling described by ELEGOO. The service material also identifies the leveling adjustment, damper, lead-screw nut, connecting arm/cantilever, slider, spring cable and mechanical-sensor cable relationships. The lead-screw-nut service guide specifies two nut-retention screws and four Z-axis top-plate screws.

The service guide's approximately 10 mm nut position is a temporary reassembly step before the arm is aligned and the Z-axis is lowered for final tightening. It is not a final assembled height or datum. Allen-key sizes are tool sizes, not proof of screw diameter or thread pitch.

These guides do **not** publish the connector-block geometry, locating surfaces, insertion path, mating dimensions, carriage/post coordinates, hole-centre patterns, thread specifications, spring-seat diameters, installed spring geometry, final support plane or permissible loads.

### X-axis crank and limit-switch distinction

**ELEGOO Self Test: X-axis Motor Status**  
https://wiki.elegoo.com/en/saturn/saturn-4-ultra-16k/self-test-x-axis-motor-status

ELEGOO explicitly lists the Mars 5 Ultra among the models covered by this guide. It identifies an X-axis motor, a crank, crank fixing screws and an X-axis limit switch; the service check describes moving the crank manually and checking smooth travel and limit-switch contact.

This adds a documented X-axis service relationship, but it does **not** supply a dimensioned crank/pivot location, angle, motion law, or swept envelope. It also does not prove that the crank rotation axis is the vat hinge axis or define the crank-to-vat linkage. The reference model therefore records `linkage_to_vat_tilt_status: UNVERIFIED`; do not use this service image to populate the vat-pivot frame or `vat_tilt_sweep`.

### Geometry-acquisition consequence

The new records remain `MANUFACTURER_SERVICE_TOPOLOGY_ONLY`. They do not populate any transform, factory geometry input or motion input. The next high-value external request is a controlled Mars 5 Ultra drawing/CAD package from ELEGOO for:
- the vat body and printer attachment, including rim, bosses/slots and FEP plane;
- the LCD module, glass/protective stack and support/mounting surfaces;
- the Z rail, carriage/cantilever, spring seats and build-plate connecting block;
- the X-axis crank, limit switch and complete OEM vat-tilt linkage;
- chassis service keep-outs and approved datum features.

Request STEP (with units and coordinate origin stated) plus dimensioned PDF drawings, revision identifiers, tolerances, material and hardware revision applicability. A STEP file without controlled provenance or a defined datum is still not sufficient to qualify fit. Continue to prefer non-destructive external metrology; do not open the printer merely to reproduce service-guide photographs.


## 9. Distributor parts-catalogue cross-check — 2026-12-11

Two regional distributor support articles cross-reference the ELEGOO Mars 5 Ultra as sales model **TL4832**, distinct from Mars 5 TL4830. The Electus Distribution article and the Jaycar NZ article have substantially matching parts tables and should be treated as regional distributor references to one parts catalogue, not as two independent manufacturer engineering sources:

- Electus Distribution, updated 2025-10-22: https://help.electusdistribution.com.au/hc/en-us/articles/44744333237529-Mars-5-TL4830-Mars-5-Ultra-TL4832-Elegoo-3D-Printer-support-EAU
- Jaycar NZ, updated 2025-10-22: https://help.jaycar.co.nz/hc/en-us/articles/44740410660121-Mars-5-TL4830-Mars-5-Ultra-TL4832-Elegoo-3D-Printer-support-JNZ

The parts table identifies, among other items:

| Distributor part number | Listed description | Relevance / limit |
|---|---|---|
| 001492 | VAT KIT [TL4832] | Exact replacement-vat identifier; no drawing or dimensions |
| 001493 | SCREEN KIT 1PC [TL4832] | Exact screen replacement identifier; no glass/module mounting dimensions |
| 001502 | BUILD PLATE KIT [TL4830/TL4832] | Shared listed kit; does not establish all cross-model interfaces or tolerances |
| 001489 | T-TYPE SCREW MOTOR [TL4832] | Z-drive service part identifier; not a screw lead, pitch or mounting drawing |
| 001662 | Mars 5 Ultra X-axis limit switch wire TL4832 | Confirms a model-specific X-axis switch-wire part number, not crank kinematics |

The catalogue also lists PFA film kit part numbers shared across several model codes. Do not infer that every shared consumable or build-plate kit implies interchangeable vat, LCD, carriage or chassis geometry. TL4832 is a **sales/model code**, not a confirmed hardware revision or serial-specific configuration. Ask ELEGOO to identify the actual unit's hardware/firmware revision from its label before issuing a controlled drawing request.

This cross-reference makes the drawing request more precise: ask support for the controlled drawings/CAD associated with VAT KIT 001492, SCREEN KIT 001493, BUILD PLATE KIT 001502 and the TL4832 X-axis tilt assembly/limit-switch wire 001662. The distributor pages publish no dimensioned geometry, tolerances, datum scheme or native CAD and do not change the 15 fit-input gaps.
