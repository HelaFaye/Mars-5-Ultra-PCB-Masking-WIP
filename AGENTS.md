# AGENTS.md

These shared rules apply throughout this repository. More-specific nested AGENTS.md files may add or specialize rules for their subtree. Follow the repository's design, safety, build, and test documentation too.

## 1. Understand the actual repository state

- Read this file, README, relevant architecture/design docs, contribution/build/test instructions, and the source involved. Trace call paths, data flow, ownership, physical interfaces, and external contracts before editing.
- Inspect the active branch, tracking/upstream refs, recent commits, status, staged/unstaged diffs, untracked/generated files, remotes, and submodules. Do not assume the default branch is active.
- Preserve user/other contributors' work. Never reset, clean, force-checkout, force-push, or overwrite changes for convenience. Fetching is not permission to merge or rebase.
- Verify actual printer model/firmware, board revision, toolchain versions, source revisions, dependency pins, and runtime configuration. Treat old notes, names, summaries, and third-party claims as leads, not proof.
- The supplied refined ZIP is the source baseline imported for this project. The accompanying PDF is an older handoff and does not describe every file or behavior in the ZIP.

## 2. Make small, evidence-led changes

- Prefer the smallest fix for a demonstrated problem. Follow the existing architecture, interfaces, units, timing, tolerances, and compatibility constraints; avoid speculative abstractions and unrelated cleanup.
- Do not invent measurements, pinouts, resin behavior, optical properties, printer protocol semantics, Z positions, mechanical clearances, or performance results. Label measurements, derived values, estimates, assumptions, hypotheses, and plans distinctly.
- Before changing APIs, binary/file formats, printer commands, persistent settings, wiring, or mechanical load paths, identify consumers and compatibility/safety consequences.
- Add focused regression coverage for confirmed bugs. Keep unrelated refactors separate.
- Keep mechanical dimensions in millimetres in CAD and document units explicitly at conversion boundaries.
- Do not silently change exposure polarity, bottom-side mirroring, board datum, image origin, or printer start behavior. These are process-critical contracts and require tests.

## 3. Plans, progress, and handoffs

- For substantial work, read the existing plan, progress/status log, decisions, and handoff first. Continue the existing record; do not create competing documents.
- Update plans when scope, priority, dependencies, or sequence change. Update progress as evidence arrives. At the end of each substantial work turn, update the relevant progress and handoff.
- Record date, changes/rationale, exact files/commits, commands and CI run links, observed results, unresolved questions, and what remains unverified.
- A handoff must work without chat history: branch/ref and commit, worktree caveats, authoritative docs, verified facts, failed/blocked checks, artifacts/logs, risks, and ordered next steps.
- Do not create tracking docs for trivial edits. Keep README, roadmap/plan, progress, verification matrix, and handoff status consistent.

## 4. Verify the actual target

- Identify the exact target: Mars 5 Ultra hardware revision and firmware, LCD/vat configuration, ESP32-S3 board revision, stepper driver breakout and sense resistor, motor/pump/tubing, resin batch/product, host OS, toolchain, and configuration.
- Run narrow tests first, then broader affected build/integration checks. Inspect output and exit status.
- Compile every CAD export mode; verify non-empty geometry, intended body/component count, bounds, manifoldness, and clearances. A successful OpenSCAD render is not a physical fit test.
- Use the most accurate emulator for the actual target/peripherals. For ESP32-S3 firmware, use qemu_esp32 when the SoC/board/peripheral models cover the path. Preserve chip/board differences; a host build or one variant's model does not prove another.
- A host build, mock, simulator, emulator, static analysis, or CAD clearance check proves only what that method covers. Use physical hardware for electrical, UV/optical, thermal, hydraulic, mechanical, chemical, sensor, timing, and printer-protocol claims not faithfully modeled.
- Separate firmware compilation from bench validation; separate printer upload acknowledgement from actual queue acceptance, print start, physical exposure, Z motion, and completed process.
- Report exactly what passed, failed, was skipped, and remains unverified. Compilation alone does not prove runtime, fit, compatibility, safety, or performance.

## 5. Integrate CI into existing workflows

- Before adding a workflow, inspect .github/workflows, triggers, jobs, matrices, permissions, and reusable workflows.
- When an existing workflow has the right trigger and purpose, add the check as a step, job, matrix entry, or reusable-workflow call. Do not duplicate triggers or repeat setup/build/test work in a separate workflow.
- Add a separate workflow only for a genuinely distinct trigger, permission boundary, schedule, runtime/isolation need, or lifecycle that materially benefits from separation; document why.
- Add deterministic regression tests and CI for reproducible defects. Use fixtures and mocks for external services and physical hardware; routine CI must never discover, upload to, start, move, or otherwise control a live printer.
- CI should cover Python scripts/tests, OpenSCAD exports, and PlatformIO firmware compilation where dependencies are available. Keep printer hardware tests, resin/process characterization, and long qualification runs separate from fast regression gates.
- For non-x86 firmware tests, use an appropriate emulator or correctly configured runner when the relevant peripherals are modeled. Clearly label model limitations.
- Verify the workflow on the actual PR/branch head and inspect logs/artifacts. A workflow file or queued job is not a passing test.

## 6. Review upstream and dependencies regularly

Applies to copied/vendored code, CAD libraries, firmware libraries, image-processing tools, printer protocols, and material/process references.

- At least monthly while an integration is active, and before releases or major integration work, check authoritative upstream commits, supported branches, tags/releases, changelogs, compatibility notes, security advisories, and fixes for known local issues.
- When touching an upstream-derived component, compare the exact local pin/vendor revision with the relevant upstream version. Verify the real source repository and device/model scope.
- Record the date, upstream repository and exact refs/versions inspected, relevant changes, and whether adopted/deferred/rejected with reason. Use existing plan/progress/handoff docs; add a tracker only when useful.
- Do not blindly update to latest. Preserve local adaptations and provenance; review diffs and API/ABI or file-format changes; adopt focused, reversible updates. Explain intentional pins and unvalidated newer versions.
- After updates, run relevant upstream tests and this repository's integration/regression checks. Recheck licensing, attribution, and security.
- Do not assume that a protocol document for another Elegoo model applies to the Mars 5 Ultra. Confirm model-specific command envelopes, fields, response codes, status values, and firmware behavior before enabling writes or motion.
- When useful, contribute generally applicable fixes to upstream projects and record the issue/PR/commit and local backport.

## 7. Provenance, safety, terminal and Git discipline

- Retain provenance for technical claims: source/path/commit, datasheet/SDS revision and page, printer firmware/model, board revision, resin batch, tool version, setup, reproducible command, units, and uncertainty.
- Separate raw observations from interpretation. Preserve negative results and contradictions; resolve them or label them unresolved.
- Do not commit Wi-Fi credentials, tokens, printer identifiers from private networks, private user/device data, proprietary firmware, or unlicensed assets. Prefer synthetic fixtures and sanitized captures.
- Default physical and printer operations to read-only or simulation. Require explicit authorization for printer writes, print starts, Z motion, UV exposure, calibration, servo movement, high-current testing, or irreversible changes. Record the target, operation, safe state, and recovery path.
- Keep the factory printer recoverable. Prefer external fixtures and reversible attachments. Do not drill, cut, glue, or permanently modify the Mars 5 Ultra unless the owner explicitly authorizes that specific change.
- Never replace the factory carriage springs, leveling hardware, or load path based only on nominal CAD. Require measured post locations, load-path review, LCD/tramming checks, and a reversible test plan.
- Disable the flipper/servo path until its complete kinematic chain, mounting, grip retention, travel limits, collision envelope, Z-park sensing, and emergency stop are independently reviewed and bench-tested.
- Do not use a GPIO state or printer idle status as the sole safety interlock for hazardous motion. A printer's idle state does not prove physical Z height.
- Provide a physical, normally-closed emergency-stop strategy that removes actuator energy. Consider what happens to the PCB if vacuum power is lost.
- Keep the printer lid closed during UV exposure. Protect eyes and skin from 405 nm UV. Do not bypass factory shielding or lid interlocks.
- Do not publish or recommend a homemade hydrochloric-acid / hydrogen-peroxide etchant recipe. Use a commercial etchant with its SDS and manufacturer's instructions.
- Follow resin/solvent/etchant SDS requirements for PPE, eye protection, ventilation, skin contact, storage, spill response, and waste disposal. Keep resin and cleaning solvents away from printer electronics and optics.
- Do not prescribe resin pigment, cure, bake, solvent-strip, or etch conditions as qualified until supported by the exact manufacturer's instructions and sacrificial-coupon tests.
- Do not assume a series diode on the ESP32 5 V feed guarantees USB/VBUS isolation. Verify the exact board power path and design deliberate power muxing/isolation.
- Specify TMC2209 current using the exact breakout's sense-resistor value, motor rating, and thermal conditions. A generic Vref value is not sufficient.
- Prefer short sequential terminal commands with visible output. Avoid opaque command chains; verify command paths, capitalization, options, branch names, and tool versions. Do not use force-push or destructive Git operations to conceal/recreate state.
- Review the final diff, working tree, generated files, test results, and documentation consistency before reporting.

## 8. Keep AGENTS.md current as the project evolves

- Treat this file as living operational guidance, not a one-time policy snapshot. When work reveals a durable project-specific rule, corrected path/command, new build/test entry point, changed dependency, emulator limitation, hardware constraint, recurring failure, security boundary, or useful workflow preference, assess whether AGENTS.md should change.
- Update the narrowest applicable AGENTS.md in the same workstream/session once the change is verified. Put subtree-specific rules in a nested file; keep repository-wide rules here. Do not duplicate inherited rules.
- Keep instructions evidence-based and actionable. Prefer a concise rule and a pointer to an authoritative design/procedure document over copying long explanations or volatile status.
- Remove or revise obsolete, contradicted, overbroad, or disproven instructions when new evidence supersedes them. Check related docs and nested guidance for conflicts.
- Do not add one-off task notes, guesses, personal commentary, or temporary debugging steps. Record transient findings in progress/handoff documentation.
- Verify referenced files, commands, workflow names, branch names, and dependency versions against the current tree before recording them. Include AGENTS.md maintenance in the diff review and handoff for substantial work.

## Project-specific rules

### Project purpose and operating boundary

This is an experimental MSLA contact-lithography / PCB masking station built around the Elegoo Mars 5 Ultra. The system is intended to prepare PCB artwork, dispense a UV-curable resist film, expose that film using the monochrome LCD, and support controlled board handling. Keep the work staged: image preparation, fixture fit, dispensing, exposure chemistry, printer integration, and double-sided handling are separate qualification gates.

The Mars 5 Ultra's published LCD specification is 8520 × 4320 pixels at 18 µm nominal pixel pitch and 405 nm illumination. Treat this as nominal pixel geometry only: it does not establish copper line/space capability, optical contrast at the board plane, or cured-resist resolution. Establish those experimentally with measured coupons.

### Source baseline and documentation precedence

- Read the root README and `docs/PROGRESS_AND_HANDOFF.md`, `docs/REVIEW_AND_REFINEMENT_PLAN.md`, `docs/VERIFICATION_MATRIX.md`, and `docs/BOM_and_Wiring.md` before substantial work.
- The refined archive imported for this project is the implementation baseline. The PDF handoff is older; do not copy code snippets from it over newer source without comparison.
- The current handoff reports **zero physical caliper fields confirmed**. Treat all vat, carriage, hood, platen, flipper, and pump dimensions as ASSUMPTION until measurements are entered with date, instrument, method, and evidence.
- The handoff includes claimed browser/host and coupon results for which raw scripts, logs, images, or measurement records are not yet present in the archive. Preserve these as reported claims, not independently verified results, until evidence is added.
- Maintain one source of truth for each firmware build. `firmware/platformio/src/main.cpp` is the PlatformIO build source; the legacy `firmware/resin_and_vac_webui.ino` must not silently diverge. Update both deliberately or retire the legacy copy with a documented migration.

### Required evidence labels

Use these labels consistently:

- **ASSUMPTION** — design parameter not measured or verified.
- **DOCUMENTED** — supported by current manufacturer or protocol documentation; record revision/date and model scope.
- **STATIC-VERIFIED** — checked by tests, code inspection, CAD compilation, or static analysis.
- **SIMULATED** — evaluated in CAD, numerical analysis, or emulator; state limitations.
- **BENCH-VERIFIED** — tested on the actual external fixture/electronics, safely isolated from printer control.
- **PRINTER-VERIFIED** — tested on the actual Mars 5 Ultra with model/firmware/setup/method and preserved evidence.

Never promote a claim without new evidence. A generated STL is not a fit test. An upload ACK is not print acceptance. A status bit is not a physical sensor.

### CAD and mechanical design

- Keep explicit datums and coordinate frames. Identify whether coordinates are LCD-centred, vat-centred, carriage-centred, or fixture-local.
- Use parametrized dimensions only when they represent measured or intentionally assumed values; label each parameter accordingly.
- Compile every `export_part` value in CI. Check empty outputs, mesh bounds, watertightness, and intended number of connected bodies. Separate print-in-place geometry from intentionally separate hardware.
- Do not label multiple disconnected shells as a complete assembly unless the assembly method and fasteners are specified.
- Validate printed material, print orientation, tolerances, creep, solvent exposure, resin exposure, load, and temperature on coupons before production use.
- Keep the carriage platen, spring spacers, and flipper as separate mechanical decisions. The spring-lockout spacers and flipper are disabled/unqualified concepts until a mechanical review and physical load-path test are complete.

### Firmware and electrical controls

- Keep remote actuator commands disabled by default until authentication, network isolation, local arming, range limits, timeout behavior, watchdog handling, and physical emergency-stop behavior are implemented and tested.
- Never start a Wi-Fi access point with an open/default password while actuator endpoints are available.
- Validate all HTTP arguments (finite values, allowed ranges, operation state, and request method); reject invalid requests without actuating hardware.
- Treat pump, vacuum, and servo actions as mutually interlocked state-machine operations. Avoid unbounded blocking loops and ensure emergency-stop checks remain responsive during every operation.
- Require edge-triggered/debounced local button handling; a held button must not repeatedly toggle a state unintentionally.
- Document active levels, pull-ups/pull-downs, connector pin numbers, external driver circuitry, fusing, wire gauge, supply ratings, and the exact SuperMini variant.
- The exact board schematic must establish whether USB and external 5 V can back-feed each other. A series diode in the buck path alone is not accepted as proof of USB isolation.
- Do not infer physical UV detection or Z position from unvalidated GPIO inputs. Specify the sensor, conditioning, fail state, wiring, and bench test.

### Exposure generation and file formats

- Test the full 8520 × 4320 image geometry, pixel pitch, board datum, origin, X/Y offsets, clipping, polarity, and front/back mirroring.
- Treat 18 µm pixel pitch as sampling, not proven process resolution. Use calibrated line/space coupons and record measured results.
- Make exposure time, light-off delay, bottom-layer behavior, layer height, and file-format version explicit configuration. Never patch undocumented binary offsets without a versioned parser/writer and round-trip tests.
- Confirm the exact UVtools command name, version, accepted input type, options, and generated file validity in CI or a pinned environment. Do not assume an older `uvtools` invocation works with current `UVtoolsCmd`.
- Keep image generation and printer upload as separate stages. Do not include printer start commands in image-generation tests.

### Printer protocol and network operations

- Treat SDCP documentation as model- and firmware-specific. A protocol description for Centauri Carbon or another Elegoo device does not establish Mars 5 Ultra semantics.
- Default to read-only discovery/status. Unit and CI tests must use mock sockets, HTTP, and WebSocket servers.
- Upload must validate file existence, format, exact file size/hash, every chunk response, transfer completion, and printer-side file verification where a supported readback/status operation exists.
- Correlate WebSocket replies with request IDs and distinguish ACK, queue acceptance, print-start status, exposure state, and completion.
- No print-start, Z-motion, or dual-side automation is permitted until the exact Mars 5 Ultra command payload, status states, timing, recovery behavior, and safe postconditions are captured and reviewed.
- Validate both side files and all required hardware states before beginning any multi-stage operation. Do not begin Side 1 if Side 2 or a later operation is already known to be invalid.
- Keep SDCP and ESP32 services on a trusted isolated LAN. Do not commit printer IPs, IDs, or network credentials.

### Resin and PCB process

- Manufacturer resin guidance takes precedence over undocumented handoff settings. Record resin product/version, batch, temperature, pigment/ink identity and concentration, layer thickness, exposure dose, wash solvent/time, cure wavelength/time, and coupon results.
- Siraya Tech Blu Clear V2 manufacturer information must be checked for each process revision. Its stated HDT and post-cure/cleaning recommendations do not establish that a high-temperature bake or acetone strip is compatible with this specific cured thin-film process.
- Do not use a 100–140 °C bake or acetone strip as a qualified step without resin-maker confirmation and controlled coupon evidence.
- Avoid arbitrary “drops per 10 mL” pigment concentration as a reproducible specification. Record mass or calibrated volume and the exact ink product; verify its 405 nm optical transmission and cure impact.
- Dose calculations based on board area × wet-film thickness are geometric starting points only. Calibrate the actual pump gravimetrically and record delivery repeatability, priming, suck-back, line compliance, and fluid temperature.
- Use a commercial etchant and its SDS/instructions. Do not include a hydrogen-peroxide / hydrochloric-acid mixing recipe.
- Record actual line width, isolation gap, edge undercut, adhesion, pinholes, etch resistance, residue, and stripping results for each coupon. Do not claim PCB process capability from display pixel pitch or a single visual pass.

### Required tests and handoff

- Python: compile scripts and run pytest; test coordinate transforms, bounds, argument validation, file hashing, chunk response handling, timeouts, and mocked protocol transitions.
- CAD: OpenSCAD render all parts and modes; fail CI on empty geometry; inspect intended disconnected component counts and mesh integrity.
- Firmware: PlatformIO compile for the exact configured ESP32-S3 target; run qemu_esp32 tests only where the peripheral model covers the behavior; separately record bench tests.
- Printer: no live write/control in routine CI. Use captured fixtures and mocks; reserve hardware tests for an explicitly approved, supervised procedure.
- Process: qualify coupon exposure, adhesion, cleaning, post-cure, etch, and strip conditions before publishing them as an SOP.
- Update progress, review plan, and verification matrix with exact evidence, command output, CI links, blockers, and next safe steps.
