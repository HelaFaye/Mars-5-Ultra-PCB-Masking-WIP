# Preliminary PCB Carrier and Printer Interface Architecture

**Status:** PRELIMINARY DESIGN / CONCEPT ONLY. Not dimensioned for manufacture, not a printer-fit design, and not authorization to install, move, expose, or modify the Mars 5 Ultra.

Review date: 2026-12-11  
Target: ELEGOO Mars 5 Ultra (exact hardware and firmware revisions still to be recorded)  
Design intent: one-sided, manually handled PCB masking demonstrator using the factory LCD/FEP optical path.

## 1. Design decision

Select a **board-datum cassette that remains with the PCB from bench loading through printer exposure**. The cassette docks to a reversible adapter carried by the original removable build plate. The original build plate, quick-release handle/connecting block, self-levelling interface, factory springs, carriage, vat, and tilt mechanism remain unmodified.

This is the preferred preliminary topology because it keeps the PCB-to-carrier datum intact and removes the need to transfer a wet, resist-coated board between a vat-rim jig and a separate carriage platen. It also avoids attaching a fixture to the moving vat or duplicating the factory tilt-release mechanism.

The adapter is only a **conceptual reversible clamp-on interface**. Its contact surfaces, clamp positions, loads, thickness, and clearance cannot be designed or released until the actual factory build plate is measured. It must not be attached to the Z carriage screws or replace, bypass, or preload the factory spring/levelling system.

The initial prototype is deliberately limited to **one board side, manual loading, passive retention, and static fit evaluation**. A powered flipper, pump, vacuum, printer control, and automated exposure sequence are out of scope.

## 2. System architecture

```mermaid
flowchart TB
    PCB["PCB workpiece<br/>copper face toward FEP during exposure"]
    K["Removable carrier cassette K<br/>3-2-1 board datums + passive edge capture"]
    CR["Bench loading / dispense / inversion cradle<br/>not attached to the vat"]
    A["Reversible printer adapter<br/>adjustable edge capture of original build plate"]
    P["Original removable build plate P<br/>OEM quick-release and self-levelling retained"]
    Z["Factory Z carriage and guide"]
    V["Factory vat / FEP / tilt-release"]
    L["Factory LCD / optical plane"]
    PCB --> K
    CR -. "supports cassette in loading and inversion orientations" .-> K
    K -->|"3-2-1 dock + positive latch"| A
    A -->|"measured reversible clamp interface"| P
    P --> Z
    V --- L
    PCB -. "process-side optical interface; gap/contact TBD" .-> V
    L --> V
```

The bench cradle is a handling fixture, not a printer component. The vat and LCD remain factory components. The diagram is functional, not a scale drawing.

### Assembly hierarchy

| ID | Element | Role | Current disposition |
|---|---|---|---|
| PCB | Workpiece | Copper-clad board; exact outline, thickness, edge plating and clamp keepouts to be supplied | Target definition missing |
| K | Board carrier cassette | Holds the PCB against its A/B/C datums and remains with it during handling | Architecture selected; geometry not dimensioned |
| CR | Bench cradle | Supports K copper-face-up for loading/dispense and for controlled inversion | Concept only; no vat mounting |
| A | Printer adapter | Reversible clamp-on docking base attached to the original removable build plate | Geometry blocked on factory plate measurements |
| P | Original build plate | Preserves the OEM mounting/levelling interface | Unmodified |
| Z | Z guide/carriage | Factory motion and load path | Unmodified; movement not authorized |
| V/L | Vat/FEP and LCD | Factory optical and peel interface | No added fixture or assumed geometry |

## 3. Board registration inside cassette K

Use a conventional 3-2-1 workholding arrangement. Datum A/B/C below are fixture datums and are distinct from the project coordinate frame named B.

- **Datum A — primary plane:** three hard, replaceable support buttons contact the PCB's FR4/back face. They establish the board plane without relying on vacuum or a large, potentially non-flat backing surface.
- **Datum B — secondary edge:** two separated, adjustable buttons contact one selected long board edge. In the board coordinate convention, use the left edge at (x=0), with contacts separated along (+y).
- **Datum C — tertiary edge:** one adjustable button contacts the adjacent front edge at (y=0).
- **Preload:** low-force, adjustable pushers on the opposite edges seat the board against B and C. Positive vertical retention is provided by removable edge-capture clips that engage only a board-defined clamp keepout.
- **Optional anti-flex support:** additional compliant, non-locating support may be evaluated on the FR4 side after measuring board flatness and deflection. It must not become a fourth hard datum or distort the board.

The workpiece drawing must identify permitted contact zones, copper/trace keepouts, board thickness, edge plating, component protrusions, and the exposure area. Do not assume that a standard unplated perimeter exists. If no safe edge-capture region is available, stop and redesign the retention interface rather than clamping over active copper or the resist film.

Replaceable datum buttons and clamp shoes are preferred to integral printed contact features. Contact material and coating remain TBD pending the actual resist, cleaner and process chemical SDS. No vacuum port is included in the first cassette.

## 4. Cassette-to-adapter interface

Define cassette frame **K** at the theoretical intersection of the board A plane, B locator plane and C locator plane. Its axes follow the board: (+x) right, (+y) away from the operator, and (+z) from the FR4 support plane toward the copper face.

Dock K to adapter A using a second 3-2-1 interface:

1. three coplanar pads establish the cassette's seating plane;
2. two separated lateral contacts establish one in-plane axis and rotation;
3. one end contact establishes the remaining in-plane translation;
4. a captive mechanical latch or screw applies seating preload and prevents accidental release;
5. an asymmetric key prevents reversed or ambiguous installation.

The dock must be inspectable, cleanable, and operable with the lid/hood and service panels in place. Do not use magnets alone as positive retention. Do not put protruding fasteners, latch arms, or tubing into the unknown vat-tilt or Z swept envelope.

The cassette-to-adapter interface should be a removable, repeatable joint. A carrier should be removable without disturbing the PCB's A/B/C registration. No numeric repeatability target is assigned until the minimum PCB feature size, registration requirement and optical calibration method are defined.

## 5. Adapter-to-factory-build-plate interface

The preferred candidate is an adjustable, reversible perimeter clamp around the **original removable build plate**, with an intermediate adapter body carrying the K docking features. This is not yet a dimensioned solution.

Public-source check (2026-12-11): ELEGOO's replacement listing describes an aluminum-alloy, self-levelling, quick-release plate, and its V2 manual shows the plate inserted into a separate connecting block and secured by a handle. Neither source supplies dimensions or CAD. A third-party STEP model found online is a Mercury X wash-station holder, not the printer's build plate; its 53.34 × 26.50 × 68.58 mm bounding box is not usable as P geometry. Keep adapter A abstract until controlled geometry or non-destructive measurements are available. See docs/PRINTER_CONSTRAINT_EVIDENCE.md for source scope.

Acceptance conditions for the eventual adapter:

- no drilling, tapping, adhesive bonding, permanent marking, or modification of the factory plate;
- no contact with or replacement of the original quick-release handle/connecting block or self-levelling components;
- no load path through factory spring seats, leveling screws, lead-screw nut, rail, or carriage fasteners;
- no clamp force that bends or dents the factory plate;
- the original build plate must still engage its OEM connecting block and handle normally;
- the adapter must be removable without tools that could damage the factory plate, unless the final service procedure explicitly requires and approves a tool;
- the adapter's full installation, removal, Z-travel and tilt-release envelopes must be measured before printer operation.

If the actual build-plate shape does not permit a secure, non-damaging perimeter clamp with adequate clearance, this candidate is rejected. The fallback is an OEM-approved replacement build-plate interface or a purpose-made spare plate with a verified factory coupling—not direct carriage-post or spring replacement.

## 6. Bench cradle and handling sequence

CR supports the cassette independently of the printer. Its support pads accommodate two gravity-supported orientations; they do not positively index or lock the cassette:

- **Loading/dispense orientation:** PCB copper face upward and fully accessible; the cradle supports the cassette frame, not the resist-coated surface.
- **Printer orientation:** the complete cassette is inverted as one assembly so the copper/resist face points toward the factory FEP. The PCB is not lifted out or re-registered during inversion.

A catch tray and removable chemical-compatible liner are required for dispense work. The cradle must keep liquids and tools away from the printer. It must not sit on, clamp to, or use the factory vat as a fixture.

The first physical sequence is:

1. Verify the board drawing, clamp keepouts, board thickness and target side.
2. Seat the dry PCB against A/B/C in K and verify all contacts without applying resist.
3. Fit the passive edge-retention clips and confirm that the board cannot fall out when K is safely inverted by hand on the bench.
4. Apply and characterize the resist only in the isolated bench setup; the film thickness, dispense volume, cure state and cleaner remain process-development variables, not design constants.
5. Lift K completely out of CR, manually invert the cassette on the bench, then reseat it on the same three pads; inspect for board slip, film disturbance and contamination. CR is not a turnover mechanism.
6. Dock K to A on the removed factory build plate for bench fit checks. Only after that passes may a separate, owner-authorized static printer-envelope review be planned.
7. Keep top and bottom artwork as separate single-side jobs. A second side requires manual unload, board reversal and a fresh datum check; the powered flipper remains disabled.

No printer power, Z motion, vat movement, UV exposure, pump or vacuum operation is part of this preliminary sequence.

### 6.1 Parametric external bench cradle / catch tray

The first concept is represented by `cad/mars5_pcb_bench_cradle.scad`. It is a **passive, non-hinged tray** that sits on a separate bench and has three raised support pads. The pads contact only selected lands on the cassette's outer perimeter frame: two on the left rail and one on the near rail. These locations are chosen to avoid the current example top-edge clip stations. The same support pattern is intended to accept K either right-side-up or inverted; when inverted, the clips point down but have a nominal floor gap.

The user must lift K clear of the tray, manually turn the entire cassette on the bench, and lower it onto the same three pads. The tray does not rotate, latch, clamp, restrain or positively index K. Its low perimeter wall is only a drip-catching concept and leaves the cassette edges accessible. It does not claim to contain a spill, resist solvent/resin, or replace a chemically compatible removable liner.

#### Example geometry inputs (all ASSUMPTION or mirrored examples)

| Parameter | Default | Evidence / boundary |
|---|---:|---|
| Cassette envelope | 90.7 × 70.7 × 7.85 mm | Mirrored from current 70 × 50 × 1.6 mm example cassette, 10 mm frame border and 2 mm clip; not measured |
| Tray side clearance | 15 mm per side | ASSUMPTION around the envelope only; not verified for future screw heads, tools or fingers |
| Tray floor | 3 mm | ASSUMPTION |
| Low perimeter wall | 2.5 mm thick × 8 mm high | ASSUMPTION; leaves the cassette edge exposed above the wall |
| Support rise | 4 mm above floor | ASSUMPTION; gives a nominal 2 mm gap below the inverted 2 mm clip downstand |
| Support pads | 7 × 8 mm, three places | ASSUMPTION; two left-rail lands and one near-rail land |

The single-piece catch-tray export is `export_part=1`; `export_part=0` is a visualization-only assembly preview with a transparent example cassette envelope and board. The preview's apparent alignment does not prove support contact, board clearance, tray access or real fit. The CAD validator classifies the exported tray as `PRELIMINARY-CONCEPT` regardless of mesh integrity.

The existing CAD CI workflow validates export mode 1 as a non-empty, one-component watertight mesh and compiles preview mode 0 separately. The exact implementation result is recorded in [the final verification matrix](VERIFICATION_MATRIX.md): 460 triangles for the tray and a 484-triangle preview, neither of which establishes real support or fit.

No hinge, pivot, shaft, latch, hold-down, handle, anti-slip foot, drain, absorbent, liner material or process surface is included. The support pads are integral with the tray in this first model. The cradle is for dry handling/layout review only until materials and the applicable process SDS are reviewed. It must remain physically separate from the Mars 5 Ultra; no printer or vat hardware is contacted.

Reproduce the CAD check with:

```sh
openscad -D export_part=1 -o bench-cradle-concept.stl cad/mars5_pcb_bench_cradle.scad
openscad -D export_part=0 -o bench-cradle-preview.stl cad/mars5_pcb_bench_cradle.scad
```

These commands compile concept geometry; they are not fabrication approval.

## 7. Optical and mechanical stack

The candidate process-side stack remains:

1. factory LCD/protective optical stack;
2. factory vat window and FEP;
3. characterized process film;
4. PCB copper/resist face toward the FEP;
5. FR4 substrate;
6. cassette support/datum features contacting the FR4 side;
7. cassette K, dock, adapter A, original build plate P and factory Z carriage.

This order is a design hypothesis, not confirmation that direct FEP contact is permissible or that the factory vat is an appropriate process vessel. Establish the actual LCD/FEP planes, protective layers, board flatness, film thickness, and permitted separation/contact condition before defining the K-to-P vertical offset. Do not use printer Z accuracy as a mechanical tolerance or infer a FEP gap from the published build volume.

The adapter should accommodate a future measured shim or adjustment stack, but no nominal shim value or hard Z stop is specified now. Any Z reference must be based on measured physical planes and a safe, independently verified travel envelope.

## 8. Load path and safety boundaries

Intended static load path:

```
PCB -> A/B/C contacts + edge retention -> cassette K
    -> 3-2-1 dock -> adapter A -> original build plate P
    -> OEM quick-release/self-levelling interface -> factory Z carriage
```

This is a topology only. It does not establish that the factory plate can carry added mass, overturning moment, peel force, or external fixture loads. The permitted added load and moment are unknown; no printer operation may be inferred safe from this sketch.

The following remain disabled/deferred:

- rigid spring-lockout sleeves and any replacement of factory springs;
- direct mounting to assumed 110 × 54 mm carriage posts;
- powered flipper/servo and double-sided automation;
- pump and vacuum retention;
- any supplemental vat hinge, cradle, or restraint;
- printer communication, upload, print start, Z motion or UV exposure.

The existing vat jig, direct-carriage platen, flipper and side enclosure remain separate legacy concepts with their existing classifications. This decision does not qualify, repurpose or release any of those STL exports.

## 9. Coordinate and tolerance model

The new carrier frame K extends the existing C/L/V/Z/P/B model:

- (K\_from\_B): PCB-to-cassette transform set by A/B/C location and measured after the board is loaded.
- (P\_from\_K): cassette-to-build-plate transform through the dock and reversible adapter.
- (P\_from\_B): composite PCB-to-build-plate transform, retained as an independent closure/check transform.
- The existing (Z\_from\_P), (C\_from\_Z), (C\_from\_L), and (C\_from\_V) transforms remain necessary.

When measurements exist, the nominal composition is:

```
P_from_B = P_from_K × K_from_B
C_from_B = C_from_Z × Z_from_P × P_from_B
```

Transform conventions must be checked before implementing composition code. All matrices remain unset now.

Do not assign a numerical registration tolerance by convenience. Derive the allowed total error from the target feature size and process requirement, then allocate it across PCB-to-K reseating, K-to-A docking, A-to-P mounting, P/Z repeatability, LCD calibration, image rasterization and angular error over the board radius. Use worst-case addition until independence and distributions are experimentally justified.

For fit, evaluate minimum separation over the entire measured insertion, Z and OEM vat-tilt envelopes. The clearance budget must include dimensional tolerance, metrology uncertainty, assembly repeatability, elastic deflection and a separately chosen safety margin. A static pose is not sufficient for a moving interface.

## 10. Prototype gates

| Gate | Work | Exit evidence | Not authorized by passing |
|---|---|---|---|
| G0 — workpiece definition | Select actual PCB revision/outline, thickness, components, edge plating, copper and clamp keepouts, target feature size | Controlled board drawing and process-side definition | Printer fit or exposure |
| G1 — cassette bench proof | Build a non-printer bench mock-up; verify A/B/C contact, board retention during manual inversion, no board slip or damage | Dated measurement record, photos, repeated load/unload and inversion readings | Mounting on printer |
| G2 — dock/adapter proof | Measure actual spare/removable factory build plate; test adjustable adapter on the plate while removed from printer | Contact map, clamp-force/deflection observations, unchanged OEM engagement and no damage | Installing/operating printer |
| G3 — static printer fit | Only after G2 and explicit owner authorization, inspect clearances with printer unpowered and normal removable assemblies handled per manufacturer procedure | All relevant physical transforms and keepouts recorded | Powered Z/vat motion |
| G4 — motion envelope | Obtain controlled OEM motion documentation or a separately authorized, guarded observation; capture full vat and Z swept envelopes | Time-ordered motion observations, datum frame, repeatability and clearance records | UV/process qualification |
| G5 — isolated retention/process coupon | On an external fixture, characterize board deflection, retention, film, exposure and peel with suitable containment and SDS | Repeatable coupon data and failure response | Production process release |

If a gate fails, revise or reject the concept; do not compensate by guessing a printer offset or increasing clamp force.

## 11. Open design inputs

- Exact PCB outline, board thickness, copper/edge plating, components and safe clamp margins.
- Exact Mars 5 Ultra hardware/firmware revision and original build-plate geometry.
- Reversible adapter clamp contact locations and maximum acceptable plate deflection/load.
- LCD, vat, FEP, Z, build-plate and chassis measurement records and transforms.
- Factory vat tilt pivot/linkage, normal/release samples, insertion path and dynamic clearance.
- Process chemistry, SDS, resist coating and cleaning compatibility.
- Allowed registration error, optical polarity, exposure dose, film thickness and release behavior.
- Required service access, lid/hood clearance, cable routing and manual recovery.

## 12. Disposition

**Selected preliminary architecture:** bench-loaded, board-datum cassette K; reversible adapter A on the original removable build plate P; factory printer interfaces retained.

**Design maturity:** architecture only. No new mating dimensions, tolerances, fasteners, materials, loads, printer-relative coordinates or fabrication-ready parts have been defined. The constraint validator must continue to report the physical fit as not testable. The architecture is not a fit claim or an instruction to install a prototype.


Coordinate-frame clarification: image raster pixels use frame I (origin at the upper-left raster corner, +U right, +V down). Physical build platform/carriage uses frame P. This explicitly resolves the earlier P/P symbol collision; I is a software convention and has no inferred physical transform.


## 13. Parametric cassette concept CAD

The first geometry study is in `cad/mars5_pcb_carrier_cassette.scad`. It models cassette K, removable retention clips, and three separate pusher-shoe profile mockups:

- an open perimeter ring around the example PCB;
- three underside support shelves intended to form Datum A;
- two fixed left-edge locator shoulders for Datum B and one near-edge shoulder for Datum C;
- three separate top-edge retention clips that overlap only the declared edge keepout;
- two B-edge and one C-edge side-preload bore locations;
- three pusher shoe mockups (two B-edge, one C-edge) in export mode 3, displayed exploded clear of K in the assembly preview;
- a transparent/example board body for visual review.

### Explicit example inputs

| Parameter | Default | Evidence and meaning |
|---|---:|---|
| Board outline | 70 × 50 mm | EXAMPLE ONLY, inherited from the previous exploratory flipper envelope; not the actual PCB |
| Board thickness | 1.6 mm | ILLUSTRATIVE ASSUMPTION only |
| Wall-to-board clearance | 0.35 mm | ASSUMPTION; not a measured tolerance |
| Edge keepout | 5.0 mm | ASSUMPTION; must be replaced by actual copper/component/clamp keepouts |
| Frame border | 10.0 mm | CONCEPT PARAMETER |
| Support shelf overlap | 6.0 mm | ASSUMPTION |
| Clip overlap | 1.5 mm | ASSUMPTION; must remain inside a board-defined inactive edge region |
| Right-edge clip stations | y = ±0.4 × example board height (±20 mm default) | ASSUMPTION; offset from B pusher axes to avoid nominal interference |
| Far-edge clip station | x = −⅓ × example board width (−23.33 mm default) | ASSUMPTION; offset from C pusher axis to avoid nominal interference |
| Clip hole | 3.2 mm | Placeholder only; no screw, thread, nut, insert or retention load has been selected |
| Side-pusher bores | 3 × 3.2 mm | Bore placeholders only; no thread/insert/screw has been selected |
| Pusher shoe face | 6.5 × 0.9 × 0.8 mm | ASSUMPTION; illustrative face length, thickness and height only |
| Pusher shoe body | 7.5 × 4.6 × 1.2 mm | ASSUMPTION; illustrative slider-body envelope only |
| Pusher shoe key | 0.65 × 0.25 mm | ASSUMPTION; asymmetric profile placeholder without a matching guide pocket |

These defaults are chosen to make an adjustable concept drawable and testable in CAD. They are not a candidate production board specification and must be replaced from the exact PCB drawing. The three support shelves provide the intended primary plane in the model, but physical board flatness and load distribution remain untested. The fixed B/C shoulders locate in-plane. The concept CAD has two B-edge pusher bores, one C-edge bore, and three separate replaceable-shoe profile mockups. The 3.2 mm nominal bores remain generic placeholders; the shoe face/body/key dimensions are illustrative only. Export mode 3 checks the three separate shoe solids, but the shoes are shown exploded from the cassette: no matching guide channel, captured retainer, thread cartridge, screw, adjustment travel, contact material, or force is modeled or selected. They are not evidence of a working preload mechanism.

### Conceptual lateral pusher and replaceable-shoe architecture

The next pusher iteration should use three **guided, replaceable edge shoes** rather than a screw tip or cylindrical pad bearing directly on the PCB:

- Two B shoes act from the right edge toward the two fixed left-edge B stops; one C shoe acts from the far edge toward the fixed near-edge C stop.
- Each shoe has a broad, rounded contact face restricted to the PCB's side edge and actual drawing-defined contact band. It must not ride onto the copper face, resist film, solder mask, plated edge, components, or the active board area.
- Each shoe is non-rotating and guided in a keyed pocket. A removable retainer captures it in the frame while allowing the shoe to move only along the preload axis. The shoe can be replaced without changing the fixed A/B/C datum features.
- A manually adjusted machine screw acts on the shoe's rear face; it never contacts the PCB directly. The preferred packaging concept is a separate replaceable thread cartridge using a captive metal insert or captured nut, rather than relying on printed-polymer threads. The insert/cartridge is itself mechanically retained and serviceable; no adhesive retention is assumed.
- The screw head remains accessible from the outside of the cassette. A positive travel stop limits shoe overtravel once travel is determined from the controlled PCB drawing and tolerance stack. The pusher is for seating the board against the fixed datums, not flattening a bowed board.
- An M3 machine-screw/insert family may be evaluated for packaging, but **is not selected**. The present 3.2 mm bores are generic placeholders, not an M3 drawing callout. No nut/insert dimensions, screw length/tip, pitch, adjustment range, stop travel, preload force, torque, spring rate, contact material, coating, or chemical compatibility is established.

The first profile-only shoe mockup is now in export mode 3. It has two B-edge shoe solids and one C-edge shoe solid, each with a rounded contact-face placeholder, slider body and asymmetric key profile. The assembly preview shows them exploded clear of K. The model has no mating guide channels, removable retainers, adjuster screw or thread cartridge; no shoe is shown installed or moving in the cassette. All dimensions are ASSUMPTION placeholders.

The vertical clip fastener stations have been moved clear of the pusher axes after the earlier default layout placed them on those axes. OpenSCAD assertions check the nominal station separation; the offsets are not a physical tolerance allowance and must be revisited against real hardware and PCB constraints.

This remains a concept-only shape study, not an implemented or tested mechanism. The current bore and shoe profile geometry must remain PRELIMINARY-CONCEPT; do not fabricate it. Before adding guide channels or retention hardware, obtain the PCB edge/keepout drawing, select candidate hardware from manufacturer drawings, and verify shoe travel, board-edge contact height and tool access against the actual cassette envelope.

The printer adapter A is intentionally absent. K's outer perimeter is reserved as a future dock datum region, but there is no defined clamp, fastener pattern, build-plate contact surface, allowable load, or Z offset.

### CAD export and readiness contract

```sh
openscad -D export_part=1 -o carrier-frame-concept.stl cad/mars5_pcb_carrier_cassette.scad
openscad -D export_part=2 -o carrier-clips-concept.stl cad/mars5_pcb_carrier_cassette.scad
```

The existing `scripts/validate_cad.py` CI matrix exports the cassette frame and the three separate clips. Both are reported as **PRELIMINARY-CONCEPT**, even when their meshes are watertight. This status prevents a generic STL `PASS` from being mistaken for a fabrication pass; it is not an approval to print. The assembly preview is `export_part=0` and includes a non-manufacturing PCB visualization plus visual pusher rods. CI compiles this preview separately and reports its mesh bounds/components as PREVIEW-ONLY; it does not certify its topology or support fabrication.

The model contains no printer-side adapter and cannot be used for build-plate fit, vat/FEP clearance, Z travel, tilt motion or load evaluation. The manifest continues to mark `preliminary_carrier_and_docking_adapter` as missing for fit purposes.
