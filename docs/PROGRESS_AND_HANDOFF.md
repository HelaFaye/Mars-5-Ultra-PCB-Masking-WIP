# Progress and Handoff

## Driver EN pull-up specified and modelled; EN boot glitch fixed — 2026-12-15

**Requested by the project owner:** "add the hardware pull-up on the driver EN line". Branch `ccr-42773056-olmqr7` from `eeb51c1` (`main` was at the same commit). The repository holds no schematic or PCB, so the pull-up is **specified** in the wiring record and **modelled** in emulation. Nothing was built or bench-tested.

**Specification** (`docs/BOM_and_Wiring.md` §3.1): R_EN, a 10 kΩ pull-up from driver EN to the 3.3 V rail that supplies the driver's VIO, placed at the breakout. The value and placement are DESIGN CHOICES. EN polarity (high = disabled) remains an ASSUMPTION until checked against the exact datasheet revision and breakout schematic. The pre-build checks are listed: breakout EN resistor or jumper and the divider against V_IH, VIO back-feed, and a bench measurement with VM disconnected.

**Emulation found a firmware defect.** `scripts/qemu_firmware_smoke.py run` gained `--en-pull up|none` (default `up`). It models R_EN as a qemu_esp32 board pull (`-device esp32s3.pin-link,pin=10,pull=up`) and adds the check "EN high from power-on": EN at its level after all 0 ns events must be 1, with no low afterwards. Results on qemu_esp32 `f00974f`, `esp32s3-supermini`, 4 MB image:

| Firmware | `--en-pull up` | `--en-pull none` |
|---|---|---|
| Before fix (`eeb51c1`) | **FAIL**: EN driven low at ≈437.16 ms for ≈0.94 ms (another run: ≈367.26 ms for ≈1.08 ms) | PASS |
| After fix | **PASS**: EN high from 0 ns, never low | PASS |

Cause: `forceSafeOutputs()` called `pinMode(EN, OUTPUT)` before `digitalWrite(EN, HIGH)`. The GPIO output latch resets to 0, so the pin drove low (driver enabled) between the calls. In Arduino core 4.0.0, `__digitalWrite()` is ignored until `pinMode()` has registered the pin with the peripheral manager (it logs "IO … is not set as GPIO"), so reordering those two calls cannot fix it. Fix: `gpio_set_level()` (ESP-IDF; writes the latch whatever the direction) sets EN = 1 and vacuum = 0 before `pinMode(OUTPUT)`; `pinMode()`'s `gpio_config()` leaves the latch unchanged. Without a pull-up the pin already read 0, so the glitch was invisible to the earlier check. Emulated durations are not wall-clock; on hardware the window is set by the core's real `pinMode()` path.

**Tests:** five new tests in `tests/test_qemu_firmware_smoke.py` use the two real captures as fixtures (the old one fails the power-on check at 437,163,055 ns, the fixed one passes). They also cover the pull-up check needing the level at 0 ns, the firmware's latch-before-`pinMode` source order (fails against the old `main.cpp`), and CI keeping the pull-up model. Local: compileall pass, pytest **118 passed**. Scratch build (pioarduino reproduction): RAM 23,056 B, app 316,829 of 1,310,720 B.

**Remaining:** build and bench-verify R_EN as specified; pulls for STEP and the vacuum MOSFET gate; boot strapping review. The hosted CI result for this change is recorded below once observed.

## Firmware switched to a 4 MB SuperMini flash profile — 2026-12-15

**Requested by the project owner** after the audit showed that the 8 MB `esp32-s3-devkitc-1` image aborts at boot on qemu_esp32's 4 MB ESP32-S3FH4R2 SuperMini model. Branch `ccr-42773056-olmqr7`, starting from `1e462ad` (`main` was at the same commit).

**Change.** Platform `espressif32 @ 9.0.0` has no SuperMini board definition. `lolin_s3_mini` uses the same module, but it would also enable PSRAM (`BOARD_HAS_PSRAM`) and switch the Arduino pin variant, so it was not used. Instead the generic `esp32-s3-devkitc-1` definition (variant `esp32s3`, QIO flash, same flags) is kept, with only its flash geometry overridden:
- `board_upload.flash_size = 4MB`
- `board_upload.maximum_size = 4194304`
- `board_build.partitions = default.csv`

Arduino's 4 MB `default.csv` partition table is nvs 0x9000/0x5000, otadata 0xe000/0x2000, app0 0x10000/0x140000, app1 0x150000/0x140000, spiffs 0x290000/0x160000 and coredump 0x3f0000/0x10000. NVS and app0 keep their former offsets. PSRAM remains disabled. Pins, flags, the actuator gate and all safety behavior are unchanged.

**Local evidence (SIMULATED).** The scratch reproduction (pioarduino `61.04.00`, same Arduino core 4.0.0 and toolchain as CI; see the audit entry) built with the same overrides:
- `HARDWARE: ... 4MB Flash`; RAM 23,056 B; app 316,813 of 1,310,720 B (24.2%).
- Bootloader header byte 3 = `0x2f` (4 MB). The partition table decoded as above.
- `qemu_firmware_smoke.py merge` produced a 4 MB image. `run` on qemu_esp32 **`f00974f`** passed all 10 checks on **`esp32s3-supermini`**, which previously aborted with `Detected size(4096k) smaller than ... (8192k)`, and also on `esp32s3-devkitc`.

**CI and tests.** The `firmware-qemu` job now boots `esp32s3-supermini`, which is also the script's default board. New test `test_firmware_profile_is_4mb_and_ci_boots_the_supermini_model` pins the profile and the CI board. Local suite: 113 passed.

**Still unverified.** The physical board is not confirmed to be a 4 MB part, so check the module marking before any flash. PSRAM is unused and untested. Nothing was flashed to hardware.

**Hosted CI on `31c06f7d0c6c6b0ab1a8b9ff7fef4d93b910f805`:** [run 49601025125](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49601025125) passed all four jobs. The registry platform 9.0.0 honored the overrides: `HARDWARE: ESP32S3 240MHz, 320KB RAM, 4MB Flash`, RAM 22,864 B, app 305,265 of 1,310,720 B (23.3%). The merged image is 4 MB. `firmware-qemu` passed all 10 checks on **`esp32s3-supermini`** at qemu_esp32 `f00974f`. Python: 113 passed. `main` was then fast-forwarded from `1e462ad` to `31c06f7`.

## Full project audit and first qemu_esp32 firmware emulation — 2026-12-15

**Branch:** `ccr-42773056-olmqr7`, started from `main` at `2f313ce31a78406c4f0366b88882304b221d0e5b` (clean tree; `origin/ccr-42773056-olmqr7` was at the same commit). This session used a real local clone and working tree, unlike the earlier API-only sessions.
**Scope:** read `AGENTS.md`, README, this record, the refinement plan, the verification matrix, the BOM/wiring notes, all scripts, firmware, CI and CAD validation output. Re-ran every repository check. Ran the canonical firmware in qemu_esp32 for the first time.
**Emulator:** [HelaFaye/qemu_esp32](https://github.com/HelaFaye/qemu_esp32) `master` at `28de0a40a0aa0ddcdc314c435323cc5a87193764`. Its patch series was built locally on Espressif QEMU `7411393a2f61e6f0b05af00276d30780769e0839` (`patches/espressif-qemu/build.sh`).

### Baseline re-run (before changes)

| Command | Result |
|---|---|
| `python -m compileall -q scripts tests` | pass |
| `python -m pytest -q` | **88 passed** (Python 3.13.18 locally; CI uses 3.12) |
| `python scripts/audit_pump_geometry.py` | runs; `[NOT QUALIFIED]` candidate envelope, as recorded |
| `python scripts/validate_printer_constraints.py` | consistent; 18 fit-input gaps; physical fit NOT TESTABLE |
| `python scripts/validate_cad.py` (OpenSCAD 2021.01) | exit 0; every mode and topology result matches the 2026-12-12 matrix |
| `pio run -d firmware/platformio` | **blocked locally**: this session's network refuses the PlatformIO registry (`api.registry.platformio.org`, `collector.platformio.org`) |

The latest hosted CI, [run 49082282516](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49082282516) on `2f313ce`, passed all three jobs. Its PlatformIO log shows that the **unpinned** `platform = espressif32` resolved to **Espressif 32 9.0.0** with **Arduino core 4.0.0** (`framework-arduinoespressif32 @ 4.40000.0`, esp32s3-libs 4.0.0), `toolchain-xtensa-esp-elf 15.2.0+20251204`, AccelStepper 1.64.0. The board is `ESP32-S3-DevKitC-1-N8 (8 MB QD, No PSRAM)`. Earlier records gave only "PlatformIO 6.2.0" (the Core CLI version), not the platform/core versions, so the toolchain had been floating without a record.

**Local firmware reproduction (scratch, not committed).** The same `main.cpp`, board and build flags were built with the GitHub-hosted **pioarduino platform `61.04.00`**. That platform carries the same arduino-esp32 **4.0.0** release, esp32-arduino-libs IDF **6.1.1** (`051e4c4eb20`) and xtensa-esp-elf **15.2.0_20251204**. AccelStepper came from the `1.64` git tag. Only PlatformIO's build-script integration differs: pioarduino's `pioarduino-build.py` replaces the registry package's repackaged `platformio-build.py`. Size: RAM 23,056 B, flash 316,717 B, against CI's 22,864 / 305,169. The emulator evidence below comes from this reproduction; the new CI job reruns it on the registry build.

### qemu_esp32 emulation results (SIMULATED)

1. **Boots and stays up on an 8 MB DevKitC model.** The firmware prints all four banner lines over USB Serial/JTAG only, as expected with `ARDUINO_USB_CDC_ON_BOOT=1`. No panic and no reset occurred in the observed window.
2. **Safe outputs hold.** The emulated GPIO logic analyzer (`la-pins=0x7fe`, GPIO1–10) shows STEP (GPIO1), DIR (GPIO2) and vacuum (GPIO8) never going high, EN (GPIO10, active-low) driven high and staying high, and the button inputs (GPIO4–7, 9) pulled up.
3. **Flash-size mismatch.** The build's bootloader header declares **8 MB** (header byte 3 = `0x3f`). On qemu_esp32's `esp32s3-supermini` model (ESP32-S3FH4R2, **4 MB**) ESP-IDF aborts at boot: `spi_flash: Detected size(4096k) smaller than the size in the binary image header(8192k). Probe failed.` → `assert failed`. **The current PlatformIO target will not boot on a 4 MB SuperMini.** The exact board in use is still unconfirmed, so the target was not changed. It was annotated in `platformio.ini`; see the plan for the decision gate.
4. **EN drive ordering.** `setup()` used to call `Serial.begin`, `delay(50)` and the NVS read before `forceSafeOutputs()`. Under `-icount shift=3` (deterministic emulated time, 8 ns per instruction, *not* calibrated to the 240 MHz part), EN was first driven high at ≈148.3–149.3 ms before the change and ≈102.9 ms after it, in two runs each. Without `-icount` the absolute times are host-dependent: one run each gave 414.9 ms and 427.9 ms, which are not comparable. The fix changes ordering only. **The window from reset to `setup()` (ROM, bootloader, core start-up) stays undriven and needs a hardware pull on the driver's EN input.** The emulator reports a floating pad as logical 0 and does not model the breakout's resistor.
5. **First-boot NVS error.** `Preferences.begin("pump", true)` (read-only) fails with `nvs_open failed: NOT_FOUND` on a fresh NVS. Its return value was ignored. Defaults were still used, because the `getFloat` defaults apply, but the condition went unreported.

### qemu_esp32 issues found and reported upstream

Issues are disabled on HelaFaye/qemu_esp32 (the API returned HTTP 410), so both reports and the fix are in **[qemu_esp32 PR #5](https://github.com/HelaFaye/qemu_esp32/pull/5)** (branch `fix/boot-flash-size-and-graceful-stop`, commit `2ad833f`):
- `boards.boot()` sized emulated flash from the image *length* (minimum 4 MB) and ignored the header's declared size. Unpadded 8 MB images therefore aborted in `spi_flash` on the DevKitC model.
- `Node.stop()` sent SIGKILL, so QEMU's exit notifier never flushed the logic-analyzer VCD. A 3 s capture came out 0 bytes.

PR #5 local verification: the new `firmware/test_boards.py` gives 22 passed (20 of them fail against the unpatched file). `radio/ faults/ kicad/ la/` plus the new tests give 48 passed, 1 skipped. A real QEMU boot of this firmware works unpadded on the DevKitC model and still aborts on the SuperMini model, as intended. Its own hosted CI had not been checked when this entry was written. **This repository does not depend on PR #5:** `scripts/qemu_firmware_smoke.py` pads the image itself and stops QEMU with SIGTERM, and CI pins qemu_esp32 `28de0a4`.

### Defects fixed in this repository

| Area | Defect (evidence) | Change | Regression test |
|---|---|---|---|
| Gerber wrapper | The one-side-per-GOO guard read sides only from X2 `%TF.FileFunction` headers, so header-less `board.gtl` + `board.gbl` were superimposed without error | Protel extensions `.gtl/.gto/.gts` (top) and `.gbl/.gbo/.gbs` (bottom) also identify the side | `test_protel_extensions_reject_top_and_bottom_without_x2_headers` |
| Gerber wrapper | The X1-compatible attribute comments the Gerber specification defines (`G04 #@! TF.FileFunction,…*`, written by KiCad when extended X2 output is off) were ignored, so the side **and negative-polarity** checks were silently skipped | Read both attribute forms | `test_x1_comment_form_attributes_are_read` |
| Calibration coupon PNG | Inclusive PIL rectangle ends made the border, QFN pads (15 px against 14 px nominal, spaces 13 px against 14 px), exposed pad (179 against 178 px) and outer coupon (1001 against 1000 px) one pixel (18 µm) larger than nominal; bars and gaps were already exact | `fill_box()` draws exact widths; feature origins unchanged; shebang moved to line 1 | `test_coupon_features_are_exactly_their_nominal_pixel_widths` |
| KiCad raster script | Unused `uvtools_command()` called `shutil.which` without importing `shutil` (dead `NameError` path from the removed `.goo` route) | Removed | existing suite |
| Firmware | EN/vacuum safe levels were driven only after serial, delay and NVS work; the NVS read-only open failure went unreported | `forceSafeOutputs()` first in `setup()` (re-asserted after peripheral setup); `begin()` result checked | `test_firmware_drives_safe_outputs_before_serial_delay_and_nvs` (source-order check) plus the emulator job |
| Build reproducibility | Platform and library floated (`espressif32`, `^1.64`) | Pinned `espressif32 @ 9.0.0`, `AccelStepper @ 1.64.0`, the versions CI already resolved | CI |

Not changed (recorded instead): exposure polarity, mirroring, datums, image origin, CAD geometry, the actuator gate (`MARS5_ENABLE_ACTUATORS=0`), and the board target. A latent `millis()` wrap comparison (`millis() >= phaseDeadlineMs`) sits in the actuator-gated code, which cannot be compiled while the gate holds. Fix it with the signed-difference idiom when actuator work is reviewed.

### New emulator check and CI

- `scripts/qemu_firmware_smoke.py merge` builds a full-chip image from `pio project metadata --json-output` (offsets from PlatformIO, chip size from the bootloader header). `run` boots it on a qemu_esp32 board with the GPIO logic analyzer and checks: the four banner lines, no panic/assert/flash-size abort, a single boot, STEP/DIR/vacuum never high, and EN held high. It writes `report.json`. The pure logic is tested by `tests/test_qemu_firmware_smoke.py` (21 tests, including a check that its pin constants match `main.cpp`).
- `.github/workflows/ci.yml`: the existing `firmware` job now also merges the image and uploads `mars5-firmware`. The new dependent job **`firmware-qemu`** builds (or restores from cache) qemu_esp32's QEMU at the pinned ref, boots the image on `esp32s3-devkitc`, and uploads logs/VCD/report. No separate workflow was added. The job never touches hardware or a printer.
- Local end-to-end run of the new script on unpatched qemu_esp32 `28de0a4` with the reproduced build: **RESULT: PASS** (10/10 checks).

### After-change local results

`python -m compileall -q scripts tests`: pass. `python -m pytest -q`: **112 passed**. CAD and constraint outputs unchanged (no CAD edits).

**Hosted CI on audit commit `a2edc384f6489cf2f026087bb38354cea96f4412`:** [run 49455621303](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49455621303) passed all **four** jobs.
- Python: 112 passed.
- OpenSCAD export validation: passed.
- PlatformIO: `Espressif 32 (9.0.0)`, RAM 22,864 B, flash 305,265 B. The merged 8 MB image held bootloader 20,096 B at 0x0, partitions 3,072 B at 0x8000, boot_app0 8,192 B at 0xe000 and the app 311,168 B at 0x10000.
- **`firmware-qemu`**: QEMU was built cold at qemu_esp32 `28de0a4`. The **registry-built** image passed all 10 checks on `esp32s3-devkitc` (EN first high at 249,184,597 ns emulated time, without `-icount`; no edges on STEP/DIR/vacuum). This closes the "registry-built image not yet emulated" gap below for the DevKitC model only.

qemu_esp32 PR #5 hosted CI on its head: "Espressif QEMU patches" (new `test_boards.py` plus qtests) **success**, run 49454499063. "Firmware in QEMU" (gbagate, meshcore-bare, t-deck, t-display-s3, wifi-start, all through the changed `boot()`) **success**, run 49454499070.

### qemu_esp32 PR #5 merged; emulator pin bumped — 2026-12-15

qemu_esp32 `master` had moved to `bf9832e` (patches 0036–0043, `la-drive`, propagation models), so PR #5 conflicted. Merge commit `1770270` on the PR branch kept both sides:
- `espressif-qemu.yml`: master's `la/**` trigger and logic-analyzer tests plus the PR's `firmware/boards.py`/`firmware/test_boards.py` trigger and tests.
- `la/README.md`: both notes.

`boards.py` merged cleanly. Master's new `firmware/gpio-validate` boots `esp32s3-supermini` with a 4 MB image (`CONFIG_ESPTOOLPY_FLASHSIZE_4MB`), which matches the PR's 4 MB `BOARD_FLASH` entry. Locally, `radio/ faults/ kicad/ la/ firmware/test_boards.py` gave 89 passed, 2 skipped. Hosted CI on `1770270` passed all four workflows: Espressif QEMU patches (runs 49458034591 and 49458038855), Firmware in QEMU (49458034595) and Legacy ESP-IDF 4.1 examples (49458034598). PR #5 was merged into qemu_esp32 `master` as **`f00974f8dd68f6b539d19b640d5b5f03a7878a59`**, and this repository's `firmware-qemu` job now pins that ref.

### Remaining unverified / blocked

- The exact ESP32-S3 SuperMini revision and its flash size remain unknown. This decides whether the target must change to a 4 MB profile (see the plan).
- The EN pull resistor on the TMC2209 breakout, and the boot-time state of every actuator line, remain unverified on hardware. The emulator does not model them.
- Everything recorded earlier stays open: the GOO seed/UVtools runtime, printer measurements, adapter A, process chemistry and all physical qualification.

### Ordered next steps

1. Identify the exact SuperMini (module marking, e.g. ESP32-S3FH4R2) and decide the PlatformIO board/flash/partition profile. Prove it with the qemu_esp32 `esp32s3-supermini` model before any hardware flash.
2. Specify a hardware pull on the driver EN line (disabled by default) from the exact breakout schematic.
3. Done 2026-12-15: qemu_esp32 PR #5 merged and `QEMU_ESP32_REF` bumped (see below). The smoke script still pads the image and sends SIGTERM itself. That is harmless with the fix and keeps the script usable on older qemu_esp32 checkouts.
4. Continue the existing GOO-seed and metrology workstreams unchanged.

## Merge completion — 2026-12-12

**PR #1:** [merged into `main`](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/pull/1).  
**GitHub PR merge commit:** `d193e7c6a5c02038cf1b4b620a854fe5896b9999`.  
**Conflict-resolution commit on the PR branch:** `eaf56778884a30981983a9d653b2d779804a037e`, with parents `c9adfd49f821b5f0cf360de73c368d9bf8022008` and `271e4ed0e709669d59d813325484dea3623bf23d`.

The base branch had advanced by one commit from merge base `68e051f048090ca2ac9d4e3c62af4d443e83d035`; its only changed path was `AGENTS.md`. The PR version of `AGENTS.md` retained every line present in the new `main` version and added the Mars 5 Ultra-specific engineering and safety rules. That superset was retained as the conflict resolution. The merge commit added the updated base as a second parent without changing the already-validated source tree.

The exact PR merge head passed all three CI jobs in [run 49011592562](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49011592562): Python tests, OpenSCAD export validation, and the generic ESP32-S3 PlatformIO compile. This compile is not exact SuperMini hardware qualification. The merge is integration of the experimental pre-alpha baseline; it does not establish physical fit, printer compatibility, resin/process performance, strength, safety, or fabrication readiness.

**Documentation structure correction:** the misplaced refinement-plan and handoff content were identified after the merge; the plan is now under `docs/REVIEW_AND_REFINEMENT_PLAN.md`, the current work log remains under `docs/PROGRESS_AND_HANDOFF.md`, and `docs/VERIFICATION_MATRIX.md` is rebuilt as a subsystem evidence matrix. The new title/path regression tests are in `tests/test_documentation_structure.py`.

**Worktree:** conflict resolution, merge, and this record update were performed through the GitHub API. No local clone or working tree was modified. Historical entries below may retain the PR's earlier draft/open state; this section supersedes those earlier snapshots.

## Documentation structure correction — 2026-12-12

The project records had drifted out of alignment: `docs/REVIEW_AND_REFINEMENT_PLAN.md` contained a stale handoff copy, while `docs/VERIFICATION_MATRIX.md` contained the engineering refinement plan. Corrected the content ownership:

- `docs/PROGRESS_AND_HANDOFF.md` remains the canonical dated progress and handoff record.
- `docs/REVIEW_AND_REFINEMENT_PLAN.md` now contains the full engineering review/refinement plan formerly stored under the verification-matrix path.
- `docs/VERIFICATION_MATRIX.md` now records CI/static results separately from subsystem qualification, with explicit statuses, remaining gates and the 18 current printer-fit evidence gaps.
- `tests/test_documentation_structure.py` asserts the three canonical H1 titles and key verification-matrix status/evidence content.

This documentation-only correction changes no CAD, firmware, printer-control, exposure-generation or process behavior. The matrix explicitly avoids treating CI passes as physical qualification.

**Exact-head CI:** [run 49013152888](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49013152888) passed on commit `20abdb759e8bc66919c777bf7555097da16cffa2`: Python **88 passed**, OpenSCAD export validation passed, and the PlatformIO compile passed. The constraint checker still reports **18 fit-input gaps / PHYSICAL FIT STATUS: NOT TESTABLE**. PlatformIO used the generic `esp32-s3-devkitc-1` board definition (22,864 bytes RAM / 305,169 bytes flash in the reported build); it is compile-only evidence, not exact SuperMini hardware qualification.


## Current continuation — pusher guide-section refinement and supplied accessory STEP audit — 2026-12-12

**Repository:** `HelaFaye/Mars-5-Ultra-PCB-Masking-WIP`  
**Branch:** `review/engineering-baseline`  
**PR:** [#1 — merged into `main` at `d193e7c6a5c02038cf1b4b620a854fe5896b9999`](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/pull/1)  
**Starting head:** `e20aca002c052c5c64ebe994bccb89ff13f41d88`  
**Geometry refinement:** `f2c58e0a20b722189461d32d583627001789ff95`  
**Manifest/test correction:** `ad8f7dbfa1b6b0e1ae8e0e46530d4e3bbceab25a`  
**Governing-aperture refinement:** `c3a423e41e4c380f1eebf72f37e9f8a9629ee49a`  
**Final SCAD guard/test alignment:** `17cf893d4d2068564cd6de773f47a667f2da07a1`  
**Latest implementation CI:** [run 49008816105](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/49008816105) passed all three jobs on exact head `17cf893d4d2068564cd6de773f47a667f2da07a1`: Python (**86 passed**), OpenSCAD export validation and generic ESP32-S3 PlatformIO compile. The exact-head CAD results were frame 1,922 triangles / one watertight component, clips 624 triangles / three components, shoes 744 triangles / three components, and a 2,858-triangle four-component preview classified PREVIEW-ONLY. The compile is not exact SuperMini hardware qualification.  
**Worktree:** changes were made through the GitHub Git Data API; no local clone or working tree was modified.

### Uploaded wash-adapter STEP audit

The supplied `698b29c699a90c39ea555637.step` imports as a valid 101-solid compound. Its 53.34 × 26.50 × 68.58 mm XYZ extents and 101-solid count match the Marathon OS Mercury X wash-station adapter listing. The STEP header provides generic Open CASCADE translator metadata, not an OEM part identifier. SHA-256: `93e12751b74b814f10358b9772f7429dca492fa9196021df7e1557057774357f`. The file is not committed. This is accessory-model corroboration only; it must not supply a Mars 5 Ultra factory plate, connecting-block or adapter-A dimension.

### Guided replaceable pusher/contact-shoe concept

- The cassette frame now includes three open-entry guide passages: two B-axis body channels and one C-axis body channel, each with a matching lateral anti-rotation keyway and a wider shallow contact-face aperture.
- The three shoe profiles in export mode 3 now use the same lateral-key orientation. The corresponding guideways are part of frame export mode 1. The default model retains the illustrative 70 × 50 × 1.6 mm board, original shoe profile sizes and new 0.20 mm body / 0.15 mm keyway / 0.20 mm face-aperture clearances; all remain **ASSUMPTION** values, not tolerance specifications.
- The blind guide ends leave a calculated 2.5 mm nominal rear wall in the current example. A coaxial 3.2 mm passage is reserved through each rear wall as an **unthreaded adjuster-access placeholder**. This does not select a screw, insert, captive-thread cartridge, nut, thread size, torque, preload, travel or material.
- Section correction: the slider body/key is 0.60 mm below the illustrative PCB mid-thickness while the broad contact face remains centred on the board edge. The main body-channel roof is **0.85 mm**, but the centred contact-face aperture governs the actual minimum roof at **0.60 mm** after separating its vertical clearance (**0.05 mm**) from its XY clearance (**0.20 mm**). The guide leaves **3.4 mm** of base-floor material, and the shoe body overlaps the contact-face profile vertically by **0.4 mm**. OpenSCAD guards enforce illustrative minima of 0.55 mm for the governing roof and 2.0 mm for the floor. These are geometric constraints, not strength allowables, printability evidence or tolerance qualification; the 0.60 mm offset, clearances and minima remain assumptions.
- The shoes remain exploded in the assembly preview. There is no modeled axial retention, captive screw/cartridge or hard stop; the guideway is a design study, not a complete pusher assembly. The frame and shoe exports remain `PRELIMINARY-CONCEPT`.
- Existing clip/pusher station assertions are retained. They test only the nominal layout envelope; they do not prove board-edge keepout, full tolerance clearance, strength or real fastener fit.

### Verification boundaries

- Keep the 18 printer/fixture fit-input gaps and all unset transforms. The cassette-to-board and build-plate docking transforms remain unknown; adapter A remains blocked.
- No controlled PCB drawing, actual edge-contact zone, copper/edge plating map, board flatness or thickness has been supplied.
- No screw/insert/captured-thread cartridge, positive shoe retainer or adjustment stop has been selected. No contact material, resin/solvent/etchant compatibility, force or board-deflection limit is established.
- No printer, vat, carriage, quick-release, UV, pump, vacuum, motion or actuator operation was performed. Do not fabricate or install the cassette.
- Validation history: first run `49008491876` on `f2c58e0` failed 14 Python tests (72 passed) because the manifest limitations list had an extra quote and a new source-text assertion expected an inline expression rather than the shared derived datum. Both causes were corrected without disabling tests. Run `49008601637` on `ad8f7db` passed all three jobs (86 Python tests, OpenSCAD and PlatformIO). The subsequent governing-aperture change is covered by run `49008816105`: all three jobs passed (86 Python tests, OpenSCAD, and generic PlatformIO compile). The 18 physical-fit inputs remain incomplete; none of these CI jobs is a physical fit or hardware qualification.

## Latest continuation — passive external bench cradle / catch tray concept — 2026-12-11

Implementation commit: `19d3e315337ba046c250ddd10ae677f7c540084a`  
Hosted CI [run 48945301271](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48945301271) completed successfully on that exact implementation head:

- Python: **84 passed**; source/constraint checks passed; printer physical fit remains **NOT TESTABLE**, with 18 fit-input gaps.
- OpenSCAD 2021.01: catch tray mode 1 produced **460 triangles, one watertight connected component**, bounds ((-62.85,-52.85,0)) to ((62.85,52.85,11)). Assembly preview mode 0 compiled with **484 triangles / one mesh component**, reported **PREVIEW-ONLY**. Cassette frame, clips and shoe exports also passed.
- PlatformIO: generic `esp32-s3-devkitc-1` build passed; compile-only, not exact SuperMini or hardware qualification.

### Concept geometry and handling

`cad/mars5_pcb_bench_cradle.scad` adds a separate external shallow catch tray with three integral raised pads. Two pads support assumed lands on the cassette's left perimeter rail; one supports a near-rail land. The locations and cassette envelope mirror the current example cassette defaults, not a measured PCB or a measured assembly.

Illustrative values: cassette envelope 90.7 × 70.7 × 7.85 mm; 15 mm nominal side clearance; 3 mm tray floor; 2.5 mm wall thickness × 8 mm wall height; three 7 × 8 mm pads; 4 mm pad rise. This leaves a nominal 2 mm gap below the assumed 2 mm retention-clip downstand when K is inverted. These are assumptions/mirrored examples only, not manufacturing dimensions or real hardware clearances.

Handling: rest K on the three pads, lift it entirely out of the tray, manually turn the whole cassette on the bench, then reseat it. There is no hinge, pivot, motor, clamp, captive locator, latch or positive indexing. The sidewalls are only a drip-catching concept; they establish no spill rating or chemical compatibility. No liner or tray material has been selected. This concept is for dry handling/layout review only.

The tray export is classified `PRELIMINARY-CONCEPT`; its preview is `PREVIEW-ONLY`. No printer/vat/build-plate/carriage interface is present. Factory adapter A remains blocked on dimensioned factory geometry.

The implementation and documentation changes were made through the GitHub API; no local clone or working tree was used or modified. PR #1 remains draft/open/unmerged.


Review date: 2026-12-11  
Repository: `HelaFaye/Mars-5-Ultra-PCB-Masking-WIP`  
Working branch: `review/engineering-baseline`  
Starting commit inspected for this handoff: `2077bb66b9cf840e0496e2a52fedf212682c6cce`  
Base branch: `main` at `271e4ed0e709669d59f43109dc44a68afa349bd9`  
Draft PR: [#1 — Initial engineering review and safety-first project baseline](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/pull/1)  
Baseline archive: `mars5_ultra_pcb_refined.zip`  
Historical handoff: `mars5_ultra_pcb_handoff.pdf`

## Previous continuation — pusher-shoe profile CAD and clip/pusher layout correction — 2026-12-11

Current branch head: `15df1b7f8a854b2a93c6e63eebae168af38d6be5`  
Key commits after the initial cassette model:
- `7fe304e10a165b7a8e3655c2ba81ad33121e72d1` — public build-plate source review and pusher design notes.
- `03e76fa5fd2bd1e2f428ac01f7cab2bf9d670264` — three standalone pusher-shoe profile exports, constraint manifest, OpenSCAD validator and tests.
- `c8c5223c8124f817fde3a6862b05519201b622ca` — documentation/handoff sync.
- `15df1b7f8a854b2a93c6e63eebae168af38d6be5` — moved clip fastener stations away from pusher axes and added OpenSCAD layout assertions.

Hosted CI [run 48944515438](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48944515438) completed successfully on the exact implementation head:
- Python: **83 passed**; constraint manifest consistent; physical fit remains **NOT TESTABLE**, with 18 missing fit inputs.
- OpenSCAD: cassette frame 1,574 triangles / 1 watertight component; retention clips 624 triangles / 3 components; shoe profiles 756 triangles / 3 components; assembly preview 2,522 triangles / 4 mesh components and explicitly PREVIEW-ONLY. Invalid export selector rejected. All cassette part exports remain PRELIMINARY-CONCEPT.
- PlatformIO: success using the generic `esp32-s3-devkitc-1` compile target only; no exact SuperMini or hardware qualification.

### Pusher shoe profile

The separate export `export_part=3` contains two B-edge and one C-edge shoe profile mockups. Each combines a broad/shallow contact-face placeholder, rectangular slider body and asymmetric key feature. The preview offsets the three pieces clear of K so they are not misrepresented as fitted.

Current dimensions are assumptions only: face 6.5 × 0.9 × 0.8 mm; body 7.5 × 4.6 × 1.2 mm; key 0.65 × 0.25 mm. No matching guide channel, captured retainer, screw/insert cartridge, adjuster screw, travel stop or installed pusher is modeled. No board contact zone, material, chemical compatibility, force, torque or thread family is selected.

### Clip-to-pusher interference correction

Review found that the prior right/far clip fastener stations lay on the B/C pusher axes. The default right clip stations are now at y=±0.4 of the example board height (±20 mm for the 50 mm example); the far clip is at x=−⅓ of the example board width (−23.33 mm for the 70 mm example). OpenSCAD assertions fail if the clip body footprint envelope overlaps the pusher bore axes. The model/manifest/verification matrix record these as assumed layout offsets and STATIC-VERIFIED nominal separation only; this is not a tolerance stack, actual PCB edge clearance, or hardware clearance qualification.

### Factory build-plate online search

The official ELEGOO replacement listing confirms aluminum-alloy construction, quick release and self-levelling; the V2 manual shows insertion into a separate connecting block and handle locking. Neither publishes dimensions or CAD. The found Marathon OS STEP file is a Mercury X wash-station adapter, login-gated and not factory plate geometry. No dimensioned factory plate CAD was found in the public-source search. Keep adapter A and P-from-K blocked; request the drawing/native CAD from ELEGOO using TL4832 and BUILD PLATE KIT 001502.

The changes were made through the GitHub API; no local clone or working tree was used. PR #1 remains draft and unmerged. Do not fabricate/install the cassette or connect it to the printer.

## Previous continuation — online build-plate evidence and pusher design direction — 2026-12-11

Starting head: f0f52b68c116daba79244a7ecb935821dde266a6  
Hosted CI on that exact head: [run 48942580978](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48942580978), all three jobs successful (83 Python tests; OpenSCAD CAD validation; generic ESP32-S3 PlatformIO compile).

### Online factory build-plate geometry search

- Official ELEGOO product page: confirms compatibility, aluminum-alloy construction, built-in levelling and quick release; no dimensioned mechanical drawing or CAD is published.
- Official V2 user manual, page 10: confirms insertion of the plate into a separate connecting block and handle retention/self-levelling; no mating dimensions are provided.
- Third-party Marathon OS STEP lead: Mercury X wash-station holder adapter only; reported bounds 53.34 × 26.50 × 68.58 mm and 101 solids refer to that adapter, not the printer's plate. Its nominally free download triggers sign-in. No file was downloaded or inspected.
- Result: no public factory plate model/dimensioned interface found in this search. Keep factory_build_plate_coupling, P_from_K, and adapter A blocked; request the controlled drawing/native CAD from ELEGOO with model identity and BUILD PLATE KIT 001502 cross-reference. Do not scale product photos.

Sources: [ELEGOO replacement plate](https://us.elegoo.com/products/mars-5-series-build-plate), [ELEGOO Mars 5 Ultra V2 manual](https://download.elegoo.com/04%20LCD%20Printer/22%20Mars%205%20Ultra/ELEGOO%20MARS%205%20Ultra%20User%20Manual%20Version-Multilingual-20240504-V2.pdf), [third-party wash adapter listing](https://marathon-os.com/library/adapter-for-elegoo-mars-5-ultra-build-pl-698b29c699a90c39ea555637).

### Replaceable lateral pusher design direction

The pusher concept now has a first profile-only CAD mockup: two B-edge shoes and one C-edge shoe, each with a broad shallow contact face, rectangular slider body and asymmetric key feature. These three pieces are exported separately in `export_part=3` and appear exploded clear of cassette K in the assembly preview. A separate CAD review also found that the earlier top-edge clip stations lay on the pusher axes; the default clip stations are now offset and fail-closed OpenSCAD assertions check their nominal separation from the three pusher axes. This is a local layout check, not a tolerance or physical-clearance result. The current model does not include matching guide channels, captured retainers, thread cartridge/insert, adjuster screw, hard travel stop or a mechanically complete installed pusher. All dimensions remain assumptions for visualization and packaging discussion only.

No shoe material, chemical compatibility, screw length/tip/pitch, insert model, adjustment travel, stop, force, torque, or board-edge keepout has been established. The shoes must ultimately contact only board-drawing-approved edge zones and must not touch the copper/resist faces or flatten the PCB. Export mode 3 is mesh/geometry CI only; existing CAD remains PRELIMINARY-CONCEPT.

### Current verification state

- Python: 83 passed.
- Constraint manifest: consistency pass; physical fit remains NOT TESTABLE, with 18 input gaps.
- OpenSCAD: cassette frame 1,850 triangles / 1 watertight component; clips 624 triangles / 3 watertight components; assembly preview 3,450 triangles, preview-only. These are mesh/compile results only.
- PlatformIO: generic ESP32-S3 compile pass only; no exact board or hardware qualification.

No local worktree was used. PR #1 remains draft and unmerged.

## Handoff summary

The current mechanical workstream remains a parametric cassette-K concept model using illustrative PCB dimensions. The branch now includes three standalone pusher-shoe profile mockups (export mode 3), separate from the frame and shown exploded in the preview. Matching guide channels, capture retainers, adjuster screw/thread cartridge and installed travel remain future design work. The bench cradle remains a separate external handling concept.

A targeted public-source search found ELEGOO product imagery and the V2 manual's build-plate/connecting-block/handle sequence, but no dimensioned factory plate drawing or CAD. A third-party STEP lead is a Mercury X wash-station adapter, login-gated and not factory plate geometry. Adapter A and the printer-side transforms therefore remain abstract and blocked. The cassette frame and clip exports remain PRELIMINARY-CONCEPT, not fabrication-ready. The independent Gerber/Excellon software workstream remains blocked on a provenance-bearing Mars 5 Ultra .goo seed and runtime UVtools v7.2.1 validation.

Do not start printer control, UV exposure, motion, vacuum/pump actuation, or resin processing as part of this software milestone.

## Repository state and working-tree caveat

- Branch: `review/engineering-baseline`.
- Head at start of the preliminary cassette continuation: `f0f52b68c116daba79244a7ecb935821dde266a6`.
- PR #1 is open and draft, targets `main`; GitHub's API snapshot at the start of this continuation reported 109 commits / 148 changed files.
- GitHub reported `mergeable=false` in the PR snapshot. Do not interpret that field alone as a confirmed conflict; inspect the current compare/status before any merge or rebase.
- The branch changes in this and the preceding cassette-design turns were performed through the GitHub repository API. No local clone or working tree was inspected or modified. Fetch the branch and inspect local status before any local editing; do not overwrite local work.
- The handoff is the continuation of `docs/PROGRESS_AND_HANDOFF.md`; do not create a competing handoff tracker.

Suggested initial local checks:

```sh
git status --short --branch
git fetch origin
git log --oneline --decorate -8 origin/review/engineering-baseline
git diff --stat main...origin/review/engineering-baseline
```

Check out or fast-forward the existing branch only after reviewing any local changes.

## CI evidence on the inspected branch head

[GitHub Actions run 19](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48790847964), commit `2077bb66b9cf840e0496e2a52fedf212682c6cce`, completed successfully:

| Job | Result | Exact boundary |
|---|---|---|
| Python tests | **31 passed** | Python 3.12; includes an actual `rsvg-convert` alpha-preservation fixture |
| OpenSCAD | **15/15 export modes passed** | OpenSCAD 2021.01; STL files were structurally inspected for non-empty/finiteness, not watertightness, fit or strength |
| PlatformIO | **PASS** | PlatformIO 6.2.0 compile using `esp32-s3-devkitc-1`; not a confirmed SuperMini board profile or hardware test |

Relevant reproducible project commands:

```sh
python -m compileall -q scripts tests
python -m pytest -q
python scripts/validate_cad.py
pio run -d firmware/platformio
```

CI does not run UVtools, generate or parse a `.goo` file, connect to the printer, flash the ESP32, move actuators, expose resin, or validate PCB chemistry.

## Current engineering baseline

### Mechanical and optical architecture

- The vat-mounted registration/dispense frame and direct-carriage vacuum platen are separate CAD concepts. No measured transform or board-transfer mechanism joins them.
- The interface contract is `docs/MECHANICAL_OPTICAL_INTERFACE.md`. It defines proposed LCD, image and board coordinate frames, an inferred exposure stack, a candidate A/B/C 3-2-1 board datum, vacuum failure cases and physical metrology requirements.
- Nominal LCD geometry used by the software is 8520 × 4320 pixels, 153.36 × 77.76 mm and 0.018 mm nominal pixel pitch. These are sampling/nominal geometry, not proven feature resolution or measured board registration.
- Mars 5 Ultra factory tilt-release exists. The handoff's separate left-hinged cradle is deferred. Characterize factory motion, swept envelope, clearance and load path before proposing any supplemental support. Do not restrain or duplicate the OEM mechanism.
- The current vat frame and carriage platen are not an assembled station. Do not design mating features until physical datums and fixture ownership are measured and selected.
- Flipper CAD remains an incomplete concept. No active flipper, servo, or double-sided motion is permitted.
- Rigid spring/lockout spacers remain unqualified and must not be installed.

### Firmware and printer controls

- Canonical firmware: `firmware/platformio/src/main.cpp`.
- PlatformIO config: `firmware/platformio/platformio.ini`; board `esp32-s3-devkitc-1` is a provisional compile target only.
- Keep `MARS5_ENABLE_ACTUATORS=0`. Firmware is network-free and non-actuating.
- `firmware/archive/resin_and_vac_webui_legacy.ino` is unsafe historical source with an open fallback AP and unauthenticated actuator routes. Never build or flash it.
- SDCP utility is local-only file metadata preflight. No printer discovery/upload/start/motion is implemented or approved.
- Do not use a printer idle/status bit or GPIO state as the sole physical Z/UV safety interlock.
- No exact ESP32-S3 SuperMini board revision, power topology, USB isolation, fuse, actuator driver, or physical normally-closed E-stop has been verified.

### Image/raster pipeline

`scripts/kicad_to_mars5_goo.py` now:
- preserves SVG alpha during rasterization;
- composites transparency onto a documented white background;
- uses the software convention white = LCD-on, black = LCD-off;
- requires physical board width/height;
- enforces exact raster dimensions at nominal 18 µm/pixel;
- rejects off-screen placement and dimension mismatch;
- exposes inversion and X mirroring explicitly;
- has deterministic tests for alpha, polarity, mirroring, coordinates and bounds.

This is **raster preparation only**. Resist polarity, real KiCad plotting semantics, board-to-LCD fiducial registration, physical orientation and exposure dose remain unqualified.

## Critical new finding: current GOO conversion calls are unsupported

Before the 2026-12-11 follow-up, both `scripts/kicad_to_mars5_goo.py` and `scripts/generate_native_cal_goo.py` created a temporary directory containing `0000.png`, then invoked the equivalent of:

```sh
UVtoolsCmd convert <temporary-slices-directory> goo <output.goo>
```

This is not a supported conversion path in the UVtools source inspected below:

1. `UVtools.Cmd/Symbols/ConvertCommand.cs` defines `convert` arguments as one existing `input-file`, a target format/type, and an optional output file.
2. `UVtools.Core/FileFormats/ImageFile.cs` lists PNG among its image extensions, but its `Convert(Type, ...)` implementation throws `NotSupportedException`.
3. Therefore the current directory-of-PNG invocation cannot be treated as a working `.goo` encoder. Do not rely on it, add a passing mock around it, or report a generated printer file until a runtime test proves a supported path.

The Python CI tests exercise SVG-to-PNG rasterization and coordinate rules only. They do not exercise UVtools conversion.

## UVtools upstream review

The latest upstream release at review time was **UVtools v7.2.1**, published 2026-12-11.

- Release: https://github.com/sn4k3/UVtools/releases/tag/v7.2.1
- Source tag: `v7.2.1`
- Tag target commit: `3cd629d1672aa93ef5fe0c2a0a7bd785264ec4e5`
- Annotated tag object: `5734ec095136df3f95550fc13ac00aa515d7b562`
- The GitHub API marks the tag as unsigned / unverified. Treat the release asset digest as integrity metadata, not a publisher signature.
- For the Linux x64 Arch package asset `UVtools_linux-x64_v7.2.1.pkg.tar.zst`, the release API lists SHA-256 `b95e0ac6ce47d160e676445d046d19b1b81d2e76c09a9d0ab060fb4ce4e34a11`. Verify the downloaded file with `sha256sum` before use. No release binary has yet been installed or runtime-tested for this project.

Relevant pinned source:
- [OperationPCBExposure.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Core/Operations/OperationPCBExposure.cs)
- [RunCommand.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Cmd/Symbols/RunCommand.cs)
- [ConvertCommand.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Cmd/Symbols/ConvertCommand.cs)
- [ImageFile.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Core/FileFormats/ImageFile.cs)
- [GooFile.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Core/FileFormats/GooFile.cs)
- [GooV5File.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Core/FileFormats/GooV5File.cs)
- [Changelog](https://github.com/sn4k3/UVtools/blob/v7.2.1/CHANGELOG.md)
- [ReflectionPropertyValue.cs](https://github.com/sn4k3/UVtools/blob/v7.2.1/UVtools.Core/Objects/ReflectionPropertyValue.cs)
- [UVtools issue #1127 — FileArray CLI implementation discussion](https://github.com/sn4k3/UVtools/issues/1127)

The v7.2.1 changelog contains a fix for millimetre-to-pixel conversion preserving dimensions that land exactly on a pixel, and a PCB-exposure correction preserving physical Gerber track/aperture widths on non-square-pixel printers. Those are directly relevant to this station's pixel mapping. Keep the version pinned for the first integration proof; do not silently float to later releases.

### Native UVtools PCB exposure API

In the inspected v7.2.1 source, `OperationPCBExposure.ValidExtensions` includes:

- Gerber: `.gbr`, `.gtl`, `.gto`, `.gts`, `.gbl`, `.gbo`, `.gbs`, `.gml`, and `.gko`;
- Excellon: `.drl` and `.xln`.

A `.gko` file is recognized as a board outline. Common file-name suffixes such as `Edge_Cuts`, `Edge-Cuts`, `Edge.Cuts`, `Outline`, and `Profile` are also detected. When using an anchor other than `None` or `MiddleCenter`, validation requires a board outline/profile to preserve physical margins.

The operation exposes properties for:
- `Files` / `AddFile` / `AddFiles`;
- `LayerHeight` and `ExposureTime`;
- `Anchor`, `OffsetX`, `OffsetY`;
- `FlipVertically` (defaults true to correct Gerber Y-up versus image-row Y-down);
- `Mirror` (display-mirror transform);
- `InvertColor` and `InvertArea`;
- `EnableAntiAliasing`;
- `MergeFiles`.

The operation uses the currently opened `SlicerFile` as its target and rebuilds its layer content. Treat the source `.goo` as a disposable template; never overwrite the only copy of a reference file.

UVtools v7.2.1 provides a more direct CLI route than the previously proposed custom C# script. `UVtoolsCmd run` accepts an operation class and repeated `-p/--property` arguments. In `OperationPCBExposure`, the public `FileArray` property is a `string[]` adapter over `Files`; its setter creates one `PCBExposureFile` per path. `ReflectionPropertyValue.SetProperties` explicitly gathers repeated values for string-array properties. The UVtools maintainer confirmed this exact usage in [issue #1127](https://github.com/sn4k3/UVtools/issues/1127), then closed the request for a dedicated `pcb-expose` command as not planned because the generic `run` path had shipped:

```sh
UVtoolsCmd run mars5-ultra-seed.goo PCBExposure \\
  -p FileArray=fixture-Edge_Cuts.gko \\
  -p FileArray=fixture-F_Cu.gtl \\
  -p LayerHeight=0.05 \\
  -p ExposureTime=8.0 \\
  -o fixture-output.goo
```

This is a **source-verified command shape, not a runtime-verified invocation**. Confirm it against `UVtoolsCmd run --help`, the actual installed v7.2.1 build, and a disposable seed before adoption. Keep the output path separate from the seed. The `FileArray` setter constructs `PCBExposureFile(path)` with its default `InvertPolarity=false`; it does not expose per-file polarity in this simple property path. Subsequent v7.2.1 source review established that this default draws Excellon holes black. The current wrapper requires `MergeFiles=true`, which composes the drill after Gerber artwork as subtractive geometry in a shared raster. Only an unusual drill-polarity override would require a reviewed `.csx`/GUI path. The merged output image and effective resist-cure polarity still require verification.

The earlier `run` source also confirms `.cs`/`.csx` scripts are supported and `-o/--output` saves the modified slicer file. Script execution remains a fallback for per-file configuration, but is not required merely to populate the Gerber file list.

#### Updated CLI integration finding (2026-12-11)

The previous handoff understated the supported CLI surface. UVtools issue [#1127](https://github.com/sn4k3/UVtools/issues/1127) documents the history: the maintainer added a generic `FileArray` reflection property to `OperationPCBExposure`, demonstrated repeated `-p FileArray=...` values with `UVtoolsCmd run`, and closed the dedicated `pcb-expose` request as not planned because the generic mechanism was available. This was confirmed directly against the v7.2.1 source:

- `UVtools.Cmd/Symbols/RunCommand.cs`: accepts an operation name/class and repeated `-p property=value`; `-o` selects output.
- `UVtools.Core/Objects/ReflectionPropertyValue.cs`: repeated properties whose type is `string[]` are collected into an array.
- `UVtools.Core/Operations/OperationPCBExposure.cs`: `FileArray` maps each path to `PCBExposureFile`; `ValidExtensions` includes Gerber and Excellon.
- Important limitation: `FileArray` creates each `PCBExposureFile` with `InvertPolarity=false`; v7.2.1 draws drill holes black in that default state. The wrapper therefore enforces `MergeFiles=true` for Excellon so the holes subtract from the shared Gerber raster. A non-default per-file polarity override would still require a reviewed script/GUI route.

A candidate, **not yet executed**, invocation is:

```sh
UVtoolsCmd run mars5-ultra-seed.goo PCBExposure \\
  -p FileArray=fixture-Edge_Cuts.gko \\
  -p FileArray=fixture-F_Cu.gtl \\
  -p LayerHeight=0.05 \\
  -p ExposureTime=8.0 \\
  -o fixture-output.goo
```

Do not use the example exposure value as a process recommendation. The seed's existing machine metadata and the actual intended settings must be reviewed. `Anchor` defaults to `TopLeft`; include a board outline when using that anchor. This command shape is source-reviewed only and still requires runtime validation against the installed v7.2.1 CLI.

## GOO seed is an explicit blocker

No validated Mars 5 Ultra `.goo` golden fixture is currently present in this project tree. UVtools v7.2.1 contains both legacy `GooFile` and `GooV5File` implementations; source recognition of a machine name containing "Mars 5 Ultra" is not proof of the correct version/header/parameters for an output file.

A promising provenance source is the manufacturer's [ELEGOO first-print guide](https://wiki.elegoo.com/en/mars/startprinting), which directs Mars 5 / Mars 5 Ultra owners to select the included USB's `printing test` `.goo` file. The guide does not provide the binary itself. If available, obtain the original test `.goo` from the supplied USB (often named `Rook.goo` in owner reports), record its source and SHA-256, and use only a disposable copy for UVtools open/save/reopen and PCB exposure tests. Do not print it or use its resin exposure settings as PCB-process recommendations.

First determine how to obtain or build a valid seed:
- obtain a known-good, non-production Mars 5 Ultra `.goo` fixture with provenance and permission; or
- use the documented UVtools API/GUI to create a minimal, valid Mars 5 Ultra file and prove it reopens in UVtools.

Record the exact format version, machine name, resolution, display dimensions, display mirroring, layer height, exposure fields, delay/wait settings, lift/retract parameters, and any model-specific fields. Do not fabricate missing machine parameters or infer file-version compatibility from the `HaveTiltingVat` property.

## Ordered next-engineer task list

### Task 1 — establish a valid UVtools seed and runtime
1. Install UVtools v7.2.1 in an isolated development environment; verify the release asset checksum.
2. Record `UVtoolsCmd --core-version`, `UVtoolsCmd --help`, `UVtoolsCmd run --help`, and relevant supported format output. Confirm the `PCBExposure` operation name and repeated `-p FileArray=...` syntax.
3. First seek the manufacturer-supplied `printing test` `.goo` on the original USB; preserve the original and record SHA-256/provenance. If unavailable, obtain a known-good non-production Mars 5 Ultra seed with provenance and permission, or investigate a reproducible slicer-generated seed.
4. Open/save/reopen the seed with UVtools v7.2.1 without modifying it; record parser output and SHA before/after. Determine expected metadata changes.
5. Run the `PCBExposure` operation on a disposable copy using the `FileArray` command shape above. Verify output parser reopen and inspect the merged artwork/drill raster. The wrapper requires `MergeFiles=true` whenever Excellon is supplied, because UVtools draws drills as black subtractive geometry after the Gerber artwork. Verify known drill hits in the rendered image and then confirm effective resist-cure polarity on a sacrificial coupon; the source-level raster convention alone is not a chemistry qualification.

### Task 2 — build a deterministic Gerber fixture
1. Create a small KiCad test board with a rectangular `Edge_Cuts` outline, asymmetric fiducials, copper pads/tracks, deliberate gaps, drill hits and distinctive top/bottom features.
2. Export Gerber and Excellon using the KiCad CLI; record KiCad version and exact commands/configuration.
3. Include known feature coordinates and physical dimensions in millimetres. Make the fixture asymmetric so X/Y mirroring, vertical flip and rotation are unambiguous.
4. Preserve original KiCad project and all raw Gerber/Excellon files as test inputs; do not retain only screenshots or rendered findings.

### Task 3 — execute UVtools PCB Exposure on a disposable seed
1. Prefer the source-supported `UVtoolsCmd run <seed> PCBExposure -p FileArray=...` route for ordinary file lists. The current wrapper rejects unsupported negative Gerber X2/job polarity rather than assuming a per-file override. Excellon drill files are supplied separately and composed through the mandatory merged-raster path.
2. Add board outline and artwork together; set an explicit anchor and measured/declared offsets. Check the operation's `FlipVertically` default and the seed's `DisplayMirror` before applying any mirror. Avoid double-flipping.
3. The current wrapper enforces `MergeFiles=true` whenever Excellon is supplied: UVtools draws black drill geometry after Gerber artwork in the shared mask. Verify the known drill hits in the generated raster; the separate drill-only layer path is not suitable for subtraction. Final resist polarity remains a separate physical coupon gate.
4. Keep polarity, anti-aliasing and all exposure times explicit. Do not infer a chemistry cure polarity from software conventions.
5. Save to a new output path. Do not add printer upload/start or connect to a live printer.

### Task 4 — validate the generated GOO
Check all of the following using UVtools reopen/parse and exported layer images:
- correct GOO format/version and Mars 5 Ultra machine profile;
- 8520 × 4320 resolution and 153.36 × 77.76 mm display geometry;
- expected layer count and exact image dimensions;
- layer pixel features at analytically predicted coordinates;
- outline, fiducials, pads, traces, clearances and drill subtraction;
- X/Y transforms, display mirror and vertical flip applied exactly once;
- black/white values, inversion scope and background exposure;
- layer height, bottom layer count, bottom exposure, normal exposure, light-off/delay/wait settings and lift/retract fields;
- reopen/save/reopen success, with any expected metadata differences documented.

Compare the Gerber-generated mask to an independently generated reference raster. The existing SVG renderer is a comparison path, not a truth oracle; resolve differences from source coordinates and aperture definitions.

### Task 5 — automate only after the manual/API path is proven
1. The unsupported directory-to-`convert` invocations in both Python generators have been removed; those scripts emit PNG reference rasters only. The source-reviewed native UVtools wrapper and its structural tests are in place, but actual invocation, seed round-trip and rendered image validation remain blocked by the missing Mars 5 Ultra `.goo` seed.
2. Add deterministic regression tests for the exact CLI/API invocation, error handling, output existence, parser reopen and raster comparisons. Mock external calls in fast CI only where genuine runtime installation is not practical.
3. Add a pinned UVtools CI job only after its Linux runtime, assets, licensing and run time are assessed. CI must use a local fixture and must never contact or control a printer.
4. Keep `--light-off` non-zero settings disabled until verified through supported native properties or a round-trip test. Never edit undocumented binary offsets.

### Parallel work after optical file generation is understood
- Continue physical metrology planning for LCD/vat/carriage transforms and factory tilt-release swept envelope.
- Obtain actual printer measurements before modifying mating CAD.
- Keep vacuum retention as an isolated bench test with pressure/leak/hold measurements and a passive catch.
- Resolve board fixture ownership and a 3-2-1 board datum before CAD integration.
- Retain the non-actuating firmware baseline; identify exact SuperMini board and power architecture before hardware work.

## Evidence and safety limits

- Project maturity remains **experimental / pre-alpha**.
- No physical Mars 5 Ultra test, vat-motion survey, UV exposure, resin/copper/etch experiment, vacuum retention test, board registration test, ESP32 board upload or actuator bench test has been performed.
- The 18 µm pitch is nominal sampling geometry, not PCB feature resolution.
- CAD success does not prove watertightness, fit, strength, clearance or assembly.
- PlatformIO success is a compile result against a provisional generic ESP32-S3 target.
- The current SVG mask convention (white = LCD-on, black = LCD-off) is a software contract only, not a qualified process polarity.
- Keep printer network access and all actuation disabled.
- Do not install spring-lockout spacers or operate the incomplete flipper.
- Do not add a second vat hinge/cradle before characterizing the OEM mechanism.
- Use commercial etchant and its current SDS; do not restore the HCl/hydrogen-peroxide recipe.
- Resin wash, cure, bake, pigment, etch resistance and strip conditions remain unqualified.

## Pull request

PR #1 remains open and draft. Do not merge merely because the source CI passes. Reconcile the current base diff, keep the main branch's `AGENTS.md` authoritative, and request/perform review of the complete diff before removing draft status.

## Handoff rule

Every substantial next session must update this file, the refinement plan and verification matrix with exact branch/commit, changes, commands, CI run, evidence level, blockers and the next safe actions. Never equate raster-generation tests, CI, or a GOO parser pass with physical exposure or PCB-process qualification.


## Continuation update — 2026-12-11

- Reviewed upstream UVtools v7.2.1 `RunCommand.cs`, `OperationPCBExposure.cs`, `ReflectionPropertyValue.cs`, `OperationScripting.cs`, `GooV5File.cs`, and `Program.cs` directly from the `v7.2.1` tag. The supported headless operation path is `UVtoolsCmd run <seed> PCBExposure -p FileArray=<path> ... -o <output>`; this is source-reviewed, not runtime-tested. See upstream [issue #1127](https://github.com/sn4k3/UVtools/issues/1127) for the maintainer's exact `FileArray` syntax and rationale for not adding a dedicated command.
- Found a manufacturer-documented seed acquisition route: ELEGOO's [first-print guide](https://wiki.elegoo.com/en/mars/startprinting) identifies a `printing test` `.goo` on the included USB. The actual binary is not published on that page. Prefer this original, provenance-bearing fixture if available.
- Updated this handoff, the refinement plan, verification matrix and README to correct the CLI route and document the `FileArray` per-file-polarity limitation.
- Current branch head after this handoff update: `f0e523f08718d692a1a70f99850819412806b860` (`chore: preserve main AGENTS.md`). Restored `AGENTS.md` byte-for-byte to the current `main` branch version, as required by the handoff's PR guidance. The preceding head's CI run [48905406212](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48905406212) had Python tests and OpenSCAD validation complete successfully; PlatformIO was still running at the last check. The earlier run [48904853914](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48904853914) completed all three jobs successfully.
- No local clone/worktree was available in this session; changes were made through GitHub's repository API. No source code, firmware, CAD, printer file, or generated fixture was changed. No GOO seed was obtained and no UVtools command was executed.
- Next blocker: obtain the original included `printing test` GOO seed (or another authorized known-good Mars 5 Ultra GOO), then install/checksum UVtools v7.2.1 and perform parser round-trip before generating any PCB output.


## Session update — 2026-12-11: CAD export guard and native Gerber wrapper

Working branch: `review/engineering-baseline`  
Parent branch head inspected: `f592d71169ee129dda85bdb3bdd0e0b75ad8c13c`  
PR: [#1 — remains open and draft](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/pull/1)

### Defects found and changes

- The `spring_lockout` variable in `cad/mars5_direct_carriage_platen.scad` was declared disabled but never used. The previous `else lockout_spacers()` branch generated the rigid spring-replacement spacers for every export selector other than `1`, including unknown values. The selector now asserts unless `spring_lockout=true` is explicitly supplied and rejects unsupported selectors.
- `scripts/validate_cad.py` now treats the platen as a normal export only for mode 1, verifies that lockout mode 2 is rejected by default, verifies that an explicit `spring_lockout=true` render is structurally non-empty, and verifies invalid selector rejection. This validates CAD export gating only; it does not authorize installation or prove fit/load capacity.
- The former SVG and native-coupon scripts called an unsupported PNG-directory-to-`.goo` conversion path. They now generate PNG reference rasters only and explicitly identify them as non-printer files.
- Added `scripts/gerber_to_mars5_goo.py`, which constructs the source-reviewed UVtools v7.2.1 `run ... PCBExposure` command with repeated `FileArray` properties. It preserves the seed by requiring a separate, non-existing output path, validates supported input extensions and outline requirements, and offers dry-run command inspection. It requires `MergeFiles=true` for Excellon and reports the expected black subtractive composition; the underlying `FileArray` entry default remains `InvertPolarity=false`.
- Added tests for outline detection, required artwork/outline, supported extensions, duplicate inputs, immutable seed/output separation, overwrite refusal and exact repeated-property command construction.

### Verification boundary and remaining blocker

The first Python CI run for code commit `81d8c294` caught a regression: the calibration canvas helper had been accidentally removed while removing the unsupported PNG-directory conversion path. All 8 failures were `AttributeError` failures for that missing helper; 28 other tests passed. The helper was restored in commit `b370b5cb`. Both hosted workflows on that corrected head then passed: [push run 39](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48907501784) and [pull-request run 40](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48907508542). Each run completed Python (**36 passed**), OpenSCAD export validation, and PlatformIO compile. OpenSCAD 2021.01 exported all 15 ordinary modes; the lockout mode was rejected by default, explicit `spring_lockout=true` exported a 1,536-triangle STL, and invalid selector 99 was rejected. PlatformIO compiled only against provisional `esp32-s3-devkitc-1`; this is not exact SuperMini or hardware qualification.

The native Gerber wrapper is structurally tested only. It has **not** been run with UVtools, and no valid Mars 5 Ultra GOO output or parser round-trip is claimed. The original manufacturer-supplied `printing test` / Rook GOO seed from the supplied USB remains the key input needed to continue. Preserve the original and use only a disposable copy. The updated branch head after this handoff correction is recorded in Git; `AGENTS.md` was re-fetched from `main` and `review/engineering-baseline` and verified byte-for-byte identical.

### Current repository state and safe next steps

- Keep `AGENTS.md` byte-for-byte aligned with `main`; it was not edited in this follow-up.
- Keep PR #1 draft. Do not merge/rebase as part of this milestone.
- Do not print, upload, start a job, move the vat/carriage, actuate the pump/vacuum, or expose resin.
- Next: obtain and hash the original Mars 5 Ultra seed; install/checksum pinned UVtools v7.2.1; validate seed reopen/round-trip; create and preserve the asymmetric KiCad Gerber/Excellon fixture and raw exports; run native PCBExposure on a disposable copy; inspect output layers and parser round-trip; validate Excellon polarity.


## Prior-art and upstream-reuse review — 2026-12-11

This review identifies reusable software and process precedents for the existing Mars 5 Ultra project. It does not claim that external code or hardware is already integrated or qualified.

### Photonic Etcher — Gerber-to-mask software

- Repository: https://github.com/Andrew-Dickinson/photonic-etcher
- Inspected ref: `master` at `7e304390eb01825aa3515fc29dbf1e6228529e01` (2024-03-19; package version 1.3.1).
- License: MIT; preserve Andrew Dickinson's 2022 copyright and license text if code is copied.
- Inspected implementation: `src/renderer/stackup-renderer.ts`, `src/renderer/pcbAPI.ts`, `src/renderer/render-to-photon.ts`, `src/renderer/build-photon-file.ts`, `src/ui/utils/pcb_api_utils.ts`.
- Useful parts: Gerber ZIP intake, `pcb-stackup` / `gerber-to-svg` rendering, automatic layer identification, per-layer SVGs, board preview, per-layer inversion, drill subtraction, per-side flips, anchor placement and offsets.
- Not reusable as-is for this printer: its serializer writes Anycubic Photon families (`.dlp`, `.pm*`, `.pw*`); it does not implement Elegoo Mars 5 Ultra GOO. Retain its Gerber/stackup concepts or selectively adapt the renderer, but route final output through the pinned UVtools PCBExposure / GOO path. Review dependency licenses and versions before vendoring packages.
- Age caveat: repository head is from March 2024. It is a good functional baseline, not a current dependency stack to import unreviewed.

### Qwicktrace / QwickFab — alignment, registration and workflow

- Repository: https://github.com/joelkoz/QwicktracePCB
- Inspected ref: `main` at `da129493096f6861ddb37b46a00a008400afb3a4` (2025-04-12).
- License: MIT; preserve Joel Kozikowski's 2021 copyright and license text if code is copied.
- Inspected implementation: `app/main/pcb/GerberData.js`, `GerberTransforms.js`, `PCBProject.js`, `app/render/AlignmentController.js`, `ExposureCanvas.js`, and `docs/profile-example-expose.txt`.
- Useful parts: explicit PCB/mm and display/pixel coordinate contracts, board bounding boxes, board-side profiles, fiducial/cursor alignment, deskew concept, repeatable stock positioning, and a double-sided workflow that keeps exposure/milling/drill placement related.
- Do not transplant its whole Electron/Raspberry Pi/CNCjs/Grbl controller stack. Its hand-written Gerber/Excellon coordinate rewrites and transforms require independent validation against modern X2, aperture, arc, and drill fixtures before any reuse. Use the coordinate model and workflow as design references first.
- QwickFab deliberately supports mixing its controller with other hardware. Our project only needs the exposure and alignment concepts, not its CNC mill or networked controller.

### University of Georgia — direct PCB photolithography process

- Part 1: https://photonics.engr.uga.edu/pcbs_with_3dprinter/index.html
- Part 2: https://photonics.engr.uga.edu/pcbs_with_3dprinter/part2.html
- Part 3: https://photonics.engr.uga.edu/pcbs_with_3dprinter/part3.html
- Author/date shown: M. A. Haidekker, April 2026. The tutorial describes photoresist-coated copper boards, Gerber-to-pixel mapping, UVtools conversion, exposure frames and double-sided handling.
- Their Halot-One Plus has 4320 × 2560 pixels at about 40 µm/pixel. Reported results include SMD features around 0.5 mm pin pitch and 0.25 mm pad width. These are source-reported outcomes for that printer/process, not Mars 5 Ultra qualification.
- Their mechanical approach removes both vat and build plate, protects the LCD with FEP, and attaches a PCB frame at the vat mounting points. They use a manual board flip for the opposite side. This is valuable prior art, but do not copy the frame or assume the Mars 5 Ultra's vat tilt, mounting geometry, swept clearance, or load path is equivalent.
- Their double-sided process uses a three-image sequence with a dark middle layer as a manual-flip pause. This is a plausible first-prototype option that avoids the unqualified active flipper; it still depends on model-specific file semantics and safe manual handling.
- Their article's Part 2 says the downloadable content is CC BY-SA. Attribute any adapted text/images and preserve the applicable share-alike terms. Do not copy article images or prose into this repository without the corresponding attribution.

### Academic process precedent

- Q. Wu et al., “Low-Cost Maskless Photolithography Using an LCD-3D Printer for Microelectronic Devices,” `Small Methods`, 2025, DOI: https://doi.org/10.1002/smtd.202501336.
- The work reports an unmodified Elegoo Mars 4 9K used as a programmable mask for photoresist-coated silicon, with feature sizes approaching 20 µm. It supports the MSLA-LCD photolithography principle. It is not a PCB etch process, does not test Mars 5 Ultra, and does not validate Blu Clear V2 as PCB resist.

### Compatibility and licensing decisions

- Direct source reuse candidates: Photonic Etcher's MIT-licensed Gerber ingestion/stackup and mask-preview functions; Qwicktrace's MIT-licensed coordinate/profile/alignment concepts.
- Keep UVtools as an external process boundary for now. UVtools is AGPL-3.0; the current wrapper launches its CLI and does not copy or link its source. A future in-process UVtools.Core integration needs a separate AGPL/compliance review.
- Important archive-format caveat: UGA's tutorial builds a ZIP renamed to `.uvp` with `config.json`, `slice/` and `preview/`. The pinned UVtools v7.2.1 source inspected here exposes `GenericZIPFile` as `.zip` and expects a `manifest.uvtools` manifest. Do not assume the tutorial's exact `.uvp` archive opens in v7.2.1 unchanged. Test it on a disposable archive or construct a GenericZIPFile-compatible package. The already-reviewed native `PCBExposure` route remains the preferred current path once a valid Mars 5 Ultra GOO seed is available.
- No external repository was cloned, copied into this tree, or executed in this review. No source reuse has yet been committed.


## Session update — CAD selector hardening — 2026-12-11

A follow-on static review found that several OpenSCAD files used a final `else` as the default/last part. A typo or unsupported `export_part` value could therefore export a plausible but incorrect component instead of failing. This was especially misleading for the pump (invalid values exported the front cover), enclosure (invalid values exported the lid), flipper (invalid values exported both concept bodies), and tube riser (invalid values exported the plain riser).

Changes on this follow-up:
- Added explicit `else if` cases and fail-closed `assert(false, "Unsupported export_part...")` branches to the jig, tube grommet, side enclosure, flipper, and peristaltic pump CAD.
- Extended `scripts/validate_cad.py` so every CAD source is invoked with `export_part=99` and CI requires the explicit assertion. The existing platen lockout denial/opt-in checks remain.
- No geometry dimensions or bodies were changed. The flipper remains an unassembled exploratory concept; the lockout spacers remain disabled by default; all mounting dimensions remain assumptions.
- Hosted CI for this patch is pending. No physical print, fit, strength, bearing, tubing or pump test was performed.

Next: inspect the CI logs for each selector assertion, then assess the pump and enclosure mesh topology/bounds separately. Do not conflate successful exports with part fit or function.


## Upstream source archive — 2026-12-11

Preserved curated upstream source snapshots under `references/prior-art/`:
- Photonic Etcher commit `7e304390eb01825aa3515fc29dbf1e6228529e01`: 32 verbatim files, including its MIT license, full application source, package manifests/lockfile and build workflows.
- QwicktracePCB commit `da129493096f6861ddb37b46a00a008400afb3a4`: 74 verbatim files, including MIT license, Gerber parsing/transformation and alignment/exposure source, profiles, relevant docs, complete example exposure-table Gerber/Excellon/KiCad sources and nine STL exports.
- `references/prior-art/ARCHIVE_INDEX.md` records all original paths, sizes and Git blob IDs. Every mirrored file currently matches the upstream tree's blob ID and size exactly (106/106).
- Omitted assets are enumerated in `references/prior-art/README.md`; notable omissions are the Qwicktrace prebuilt `pcb2gcode.zip`, unrelated CNC/etch-tank assets and manuals, and Photonic Etcher artwork/demo output.
- These are reference sources, not an integration. Photonic's output binary serializer is Anycubic-specific. Qwicktrace's CNC/GPIO/laser control code is not imported or run. No printer or actuator interfaces were enabled.

### Next source-reuse tasks
1. Build deterministic tests around the archived Qwicktrace example Gerber/Excellon job and compare parsing/bounds with current `scripts/gerber_to_mars5_goo.py` and UVtools.
2. Prototype a project-owned Gerber intake/stackup preview, reusing well-supported libraries rather than copying Anycubic file generation.
3. Define a board-frame/LCD-frame transform and registration data model inspired by Qwicktrace, then test it with asymmetric fiducial fixtures. Keep physical coordinates ASSUMPTION until measured on the Mars 5 Ultra.
4. Use the UGA manual-flip workflow as a possible double-sided prototype; leave the powered flipper disabled.


## Archived Qwicktrace input-fixture regression — 2026-12-11

Added deterministic tests using the preserved Qwicktrace Exposure-control example:
- The wrapper accepts its eight copper/mask/legend/paste Gerber images, the `Edge_Cuts` profile Gerber, and metric Excellon `.drl` as input paths.
- Tests assert the real Gerber X2 `TF.FileFunction` metadata (Top/Bottom Copper, Soldermask, Legend and Profile) and Excellon drill header survive the archive.
- Tests verify the wrapper emits one repeated `FileArray` per selected layer, preserves the seed bytes, and does not create an output itself.
- The `.gbrjob` file is explicitly excluded from `FileArray` because it is board-job metadata, not a supported image/drill input extension.
- This is a path/metadata/command-construction regression only. UVtools v7.2.1 is not invoked and no GOO seed is available; actual Gerber parsing/rendering, drill-hole overlay in a generated GOO, output encoding, and effective resist-cure polarity remain blocked by the manufacturer seed requirement.


## CAD mesh-topology validation — 2026-12-11

Expanded `scripts/validate_cad.py` beyond STL byte/facet checks:
- Binary STL detection uses the declared triangle count and exact file length before considering ASCII text, including for valid binary headers that begin with `solid`.
- Reports CAD-unit bounds, connected-component count, boundary edges, non-manifold edges, and degenerate triangles.
- Ordinary exports are expected to be one watertight connected component. The flipper combined export is expected to remain two unassembled bodies; the opt-in spring-lockout export is expected to remain four independent spacers.
- Adds synthetic regression fixtures for closed and disjoint solids, an open surface, a degenerate facet, and ASCII STL.
- These are mesh-topology checks only—not fit, printability, dimensional tolerance, load capacity or strength qualification. Hosted CI is pending for this change.


## OpenSCAD mesh-topology findings — 2026-12-11

The first hosted run with the mesh analyser exposed two already-present component-count discrepancies:
- `mars5_side_station_enclosure.scad` `export_part=1` has **4 watertight disconnected components**. Its source comment already says it emits multiple separate bodies; CI now records 4 rather than assuming a single connected enclosure. Do not treat the STL as a finished one-piece enclosure; the mounting-ring and internal supports still need an explicitly fastened assembly/interface.
- `mars5_carriage_flipper.scad` `export_part=1` (yoke bracket) has **2 watertight disconnected components**, not one. Its combined `export_part=3` has **2 components** as well, so it is not a verified three-independent-body export of bracket and fork. The flipper remains exploratory, incomplete and disabled; do not print/install it as a mechanism until the yoke, fork, pivot, grip, stops and clearances are redesigned and reviewed.
- All other documented valid CAD exports in the run were one watertight component. The explicit lockout option produced four watertight spacers, but remains denied by default.
- All six invalid selectors were rejected. The OpenSCAD run did not establish physical fit, printability, mechanical strength or actual assembly.


## Gerber Job File input support — 2026-12-11

Added safe expansion of one standard KiCad/Gerber `.gbrjob` manifest in `scripts/gerber_to_mars5_goo.py`:
- The manifest's individual `FilesAttributes[].Path` files are expanded relative to the job file and forwarded as repeated UVtools `FileArray` inputs.
- The `.gbrjob` descriptor itself is never forwarded as image artwork.
- Excellon files remain explicit separate positional inputs because the archived Qwicktrace job manifest does not list its `.drl` file.
- Absolute paths, drive-qualified paths, parent traversal, project-root escapes, multiple job manifests, malformed JSON and empty/malformed file lists are rejected.
- Tests use the archived Qwicktrace Exposure-control job plus its metric Excellon file, and negative path-traversal fixtures. UVtools execution and GOO generation remain blocked by the missing Mars 5 Ultra seed.


### CI correction note — Gerber Job File input order

The first hosted run after adding `.gbrjob` expansion caught that `validate_inputs()` was still applying its pre-existing extension check to the raw argument list before calling the new expander. Result: the real archived .gbrjob fixture and two path-security tests failed early with “Unsupported PCBExposure input extension”; the helper itself was not reached. The validator now expands manifests before checking the resolved individual Gerber/Excellon extensions. The failed test run is preserved as evidence; verification is pending on the corrected commit.


## Gerber Job File layer-selection safety — 2026-12-11

The initial `.gbrjob` expansion implementation selected every `FilesAttributes` entry. Review against UVtools v7.2.1 source showed that its `FileArray` property only constructs `PCBExposureFile(path)`, leaving per-file `InvertPolarity=false`; its Gerber parser handles in-file `%LPD/%LPC` but does not import the job's `FilePolarity` metadata. Qwicktrace's example includes negative-polarity solder-mask files alongside copper, paste and legend, so silently forwarding all entries was unsafe.

Updated design:
- A job manifest now requires one or more explicit `--job-file-function 'Copper,L1,Top'` arguments; repeat the option to request additional exact FileFunction values.
- Only requested function entries are added as artwork. `Profile` entries are automatically included as board outline, and UVtools must recognize their filename/extension as an outline.
- Selected entries declaring a negative/non-positive `FilePolarity` are rejected because the wrapper cannot map that metadata to UVtools' per-file polarity property.
- Unselected solder-mask, paste and legend artwork is excluded by default. Excellon remains a separately supplied positional input and requires merged raster composition; generated drill-hole placement/polarity still requires image inspection against known hits.
- Added tests for explicit copper selection, automatic profile inclusion, negative layer exclusion, unknown selection, and negative-polarity rejection.


## UVtools Excellon merge contract — 2026-12-11

Source review of pinned UVtools v7.2.1 `OperationPCBExposure`, `GerberFormat`, and `ExcellonDrillFormat` established:
- Gerber dark image polarity is drawn white when `InvertPolarity=false`; Excellon drill circles are drawn black when `InvertPolarity=false`.
- With `MergeFiles=true`, artwork is drawn first and drill geometry later into the same matrix, so Excellon can subtract drill holes from the Gerber mask.
- With `MergeFiles=false`, each Excellon input gets its own black-only image; the operation skips layers with no nonzero pixels. Drill subtraction therefore does not happen.
- The wrapper now refuses Excellon inputs unless `--merge-files` is supplied, requires at least one non-outline Gerber artwork file, and logs the expected subtractive geometry behavior.
- The pinned Gerber parser does not map X2 `TF.FilePolarity` to PCBExposure per-file inversion. The wrapper now rejects negative-polarity X2 Gerber artwork both when explicitly selecting a .gbrjob FileFunction and when passing a Gerber path directly. This does not prove the positive Gerber/resist cure polarity; actual mask inspection and coupon verification remain mandatory.


### Path containment regression — symlink escape

Added a .gbrjob security test where a project-relative layer path is a symlink to a file outside the job directory. The wrapper resolves symlinks and rejects the escaped target before checking the file extension or passing it to UVtools.


### CAD disconnected-body diagnostics

The STL analyser now records the triangle count and 3D bounds of each connected component, not only the total component count. CI logs will identify the specific spatial extents of detached bodies in the flipper and side-station enclosure. The synthetic two-tetrahedron fixture verifies stable component ordering and each component's individual bounds.


## Measured-in-CI CAD component diagnostics — 2026-12-11

Hosted OpenSCAD 2021.01 validation on branch commit `b4a9bc760379b96d7601e208ae5e9e37c6855c1a` now reports each disconnected STL component's triangle count and bounding box. The run passed all documented selectors, topology, lockout-deny/opt-in and invalid-selector checks.

### Flipper discontinuity

- `mars5_carriage_flipper.scad` mode 1 (yoke bracket) consists of two watertight mesh islands:
  - 32 triangles, min `(-10, -34, -40)`, max `(6, -12, 14)`: the vertical pivot/arm block.
  - 404 triangles, min `(45, -35, 6)`, max `(65, 35, 12)`: the carriage mounting plate.
- The X interval from 6 to 45 mm is a 39 mm separation; there is no connecting geometry. This is a confirmed structural discontinuity in the yoke as named. No bridge was added because that would be a load-bearing design decision without a reviewed pivot, servo axis, lever arm, collision envelope, material or measured carriage interface.
- Mode 2 fork is one closed mesh (60 triangles; bounds `(-88,-32,2.3)` to `(-10,-14,11)`). In combined mode 3 it shares a connected component with the vertical arm block, while the 404-triangle mounting plate remains isolated. Do not treat this as an assembled or actuable flipper.

### Side-station enclosure interfaces

Mode 1 contains four watertight components:
- External pump-mount pod: 268 triangles, min `(-64,9,0)`, max `(-16,73,52)`.
- Main enclosure shell: 1,488 triangles, min `(0,0,0)`, max `(118,82,96)`.
- Internal support 1: 112 triangles, min `(8.6,22,2.6)`, max `(52.6,27,18.6)`.
- Internal support 2: 112 triangles, min `(8.6,56,2.6)`, max `(52.6,61,18.6)`.

The pump pod meets the main shell at the nominal X=0 plane; the two internal supports start at the nominal floor top Z=2.6 mm. These are face-contact interfaces, not a boolean-connected/fused manifold. The source has no verified fastening or retention method for these joints. This is not accepted as a complete enclosure assembly until mechanical attachment/retention and serviceability are drawn and reviewed.

### CI evidence at this head

- Push run `48916685080`: Python tests **53 passed**; OpenSCAD export/topology validation **passed**; generic ESP32-S3 PlatformIO compile was still running at the last poll.
- PR run `48916689926`: created for this same head; poll for final completion before handoff.
- Scope remains static/software validation only. No physical fit, load, printability, printer motion, pump, vacuum, UV or process claims are made.


## Gerber Job metadata/header consistency check — 2026-12-11

The .gbrjob parser now compares each selected/profile entry's declared FileFunction with the referenced Gerber's actual X2 TF.FileFunction header when present. A stale manifest can no longer silently relabel (for example) top copper as bottom copper. A mismatch is rejected before UVtools is invoked. The real Qwicktrace top copper and profile files are used to assert the expected X2 function strings; a synthetic top/bottom mismatch is a negative regression test.


### X2 Function matching correction

The first CI run with the real Qwicktrace job caught a valid KiCad shorthand: the .gbrjob entry declares `Profile`, while the corresponding Gerber's X2 header says `Profile,NP`. The strict equality check was too strong. It now permits exactly this standard profile shorthand and still requires exact matches for copper layer/side functions. A dedicated regression covers both the permitted shorthand and mismatched copper sides.


## STL triangle-orientation validation — 2026-12-11

The CAD mesh analyser now records oriented edge traversal in addition to edge incidence. A closed mesh edge must be used by exactly two faces in opposite directions; if both adjacent faces traverse the shared edge the same way, CI reports an orientation conflict. Added a reversed-tetrahedron regression alongside the valid closed tetrahedron, open triangle, disconnected solids and degenerate-facet fixtures.


## UVtools PCBExposure source contract and CLI example — 2026-12-11

Pinned UVtools v7.2.1 source review establishes:
- `PCBExposureFile.IsBoardOutline` recognizes `.gko` or names ending in `Edge_Cuts`, `Edge-Cuts`, `Edge.Cuts`, `Outline`, or `Profile`. `ExecuteInternally` excludes these files from `orderFiles`; they are reference geometry for board bounds/anchor placement, not exposure layers.
- `ValidateInternally` requires at least one non-outline artwork file. A non-centre anchor requires a board outline. The wrapper's outline filename validation matches this behavior.
- `ExecuteInternally` first draws all non-outline artwork into a shared matrix, draws drills after artwork, flips the raster vertically once, then either emits individual layers (`MergeFiles=false`) or one composed exposure layer (`MergeFiles=true`). Excellon draws as black holes. If it is not merged, the drill-only layer is black-on-black and skipped as empty.
- Consequently the wrapper rejects any Excellon input unless `--merge-files` is supplied. A separate output file per board side is the preferred manual-flip workflow; do not combine top/bottom copper in a single invocation unless superposition is intended and tested.
- README includes a dry-run command for top copper plus separately supplied metric Excellon. This is not an execution result; it awaits the actual Mars 5 Ultra seed.


## Single-side-per-GOO guard — 2026-12-11

The wrapper now rejects mixed top and bottom artwork in one conversion, whether side identity comes from explicit `.gbrjob` FileFunction selections or direct Gerber X2 headers. This prevents a dual-sided fabrication job from silently superimposing both copper sides into one UVtools raster (including when `--merge-files` is required for Excellon subtraction). Added regressions for both the archived Qwicktrace job and direct X2 files. The intended two-sided path remains separate top and bottom GOO outputs with a deliberate manual flip; neither active flipper nor automatic printer sequencing is enabled.


### CI follow-up — one-side fixture correction

The first hosted run after adding the mixed-side guard correctly rejected the pre-existing accepted-fixture test because it still supplied both `F_Cu` and `B_Cu` in one invocation. The test has been corrected to model the intended top-side conversion only (top copper + profile + drill) and now also asserts the built command contains `MergeFiles=true`. Separate negative tests cover top+bottom rejection in both .gbrjob selection and direct X2 inputs.


## Peristaltic pump geometry audit — 2026-12-11

Static arithmetic review of `cad/nema17_peristaltic_pump.scad` (no geometry modified):
- `stator_inner_r=28.25` mm; bearing outer radial limit is 26.5 mm; the nominal radial roller-to-stator gap is 1.75 mm.
- With the assumed 4 mm tube OD / 2 mm ID, this is 2.25 mm below the outside diameter and 0.25 mm below the nominal lumen size. It is an apparent full-occlusion target; tube force, material strain, torque, life, flow and resin/solvent compatibility are unknown.
- Bearing posts are 7.85 mm against a stated 8 mm bore (0.15 mm nominal diametral clearance).
- Rotor bearing centre height in its local frame is 6.0 mm; stator tube-channel centre height is 6.5 mm, a 0.5 mm offset.
- The stator has a 3 mm bottom web outside a Ø23.2 mm centre bore. The rotor plate is 2.5 mm thick at Z=0 and its arms extend beyond that centre bore. Thus a naive same-origin placement intersects the stator bottom web. There is no documented assembly transform/orientation to resolve this.
- Recorded in `docs/BOM_and_Wiring.md`, `docs/REVIEW_AND_REFINEMENT_PLAN.md`, and `docs/VERIFICATION_MATRIX.md`. Do not bridge/offset parts by guesswork; first make an explicit assembly model with shaft access, bearing retention, cover and tube path. No pump or tubing test has been performed.


## CAD status labels — avoid false release signal

The STL validator separates mesh integrity from assembly readiness:
- `PASS` is reserved for a structurally valid single-body export. It is a mesh/topology result only—not physical fit, strength, printability, or installation approval.
- The flipper yoke and combined export report `KNOWN-ISSUE` with explicit “NOT FOR FABRICATION” notices. Their meshes are individually watertight, but the carriage plate remains disconnected from the pivot/arm block by a 39 mm X gap.
- The side-station main enclosure reports `KNOWN-ISSUE` / unqualified assembly because the pump pod and two supports are separate bodies with no verified fastening.
- The four-spacer spring-lockout export is an explicit CAD opt-in and now reports `NOT-QUALIFIED`, not `PASS`: it is four independent sleeves with unmeasured dimensions and no verified carriage load-path/tramming compatibility. The default export remains fail-closed.
- Any future accepted multi-body export without a specific release note falls back to `NOT-QUALIFIED`; unexpected component counts and mesh defects still fail CI.

This is a reporting and regression-test correction only; it does not alter CAD geometry, authorize installation, or make CI fail on the documented exploratory states.


## Peristaltic pump axial-envelope candidate — 2026-12-11

To make the previously unresolved stator/rotor transform reviewable without changing nominal geometry, the pump CAD now names its axial dimensions (`stator_floor_h`, `rotor_plate_h`, `rotor_pin_extra_h`, `tube_channel_center_z`, `front_cover_h`, etc.) explicitly. `scripts/audit_pump_geometry.py` reads those top-level SCAD numeric assignments using a restricted arithmetic evaluator; it does not execute arbitrary Python or OpenSCAD source.

A stator-inverted orientation hypothesis yields a nominal rotor offset range of 0.15–1.10 mm where:
- the rotor plate remains clear of the front-cover plane;
- the full tube-channel axial opening remains within the 7 mm roller bearing height;
- the 0.4 mm bearing-pin extension stops before the stator's inverted 3 mm base web.

The midpoint candidate is Z=0.625 mm. At that point: cover gap 0.625 mm, pin/web clearance 0.475 mm, bearing/channel axial margin 0.475 mm, centre-height offset 0.875 mm. This is not a full 3D collision check and must not be treated as fabrication geometry. Actual motor/shaft dimensions, cover retention, bearing and tubing products, full tube path, clearances, torque and flow remain open. The script prints `NOT QUALIFIED` by design.

Added tests verify source parameter extraction, the feasible range and candidate clearances, and rejection of arbitrary expressions. No pump CAD export mode or actuator code changed.


### Pump audit implementation correction

The first implementation pass exposed two source-edit defects before acceptance: the cover-height parameter became self-referential during a broad substitution, and the numeric assignment parser's regular expression was over-escaped. The follow-up fix restores `front_cover_h=2.8`, uses the named parameter in the cover module, names the 0.15 mm bearing-pin diametral clearance in SCAD, and corrects the parser. The audit now derives the clearance from the SCAD source instead of embedding it in the Python calculation. CI is required before this report is considered valid.


### Pump audit parser follow-up — module-local declaration formatting

After registering the dataclass module correctly and moving source parameters to one assignment per line, CI reached the source parser and found the rotor module still declared `hub_h` and `plate_h` on one line. The intentionally limited parser treats one declaration per line; the two local declarations are now split. This preserves both values and geometry. The preceding run recorded 60 passing tests and three failures isolated to the same parser line. Verification is pending on the corrected commit.


### Pump source parser scope

The SCAD parameter reader now matches only unindented top-level declarations. Module-local convenience variables are not imported into the audit parameter namespace. A regression ensures an indented local assignment cannot shadow or replace a top-level parameter.


### Pump concentric fit and retention audit extension

The source-driven candidate now also calculates the centre-bore/hub and cover-aperture/hub radial clearances, the rotor-arm radial extent against the cover aperture, and the width of the feasible axial-position window. Current nominal results: 4.1 mm stator-bore/hub radial clearance, 1.5 mm cover-aperture/hub radial clearance, 12.5 mm potential arm-to-cover capture overlap, and a 0.95 mm axial window.

Crucial boundary: no positive axial locating or bearing-retaining feature is represented in CAD. The cover geometry may block the arms from passing through its aperture, but no bolt/fastener or preload/load path is qualified. Treat this as an interface to design, not a completed retention system.


## CI package-feed isolation — 2026-12-11

A GitHub-hosted runner began returning HTTP 403 for the configured Microsoft Ubuntu package feed during the workflow's full `apt-get update`. This failed before dependency installation or Python tests and is unrelated to repository code. Both CI package-install steps now restrict apt to the runner's Ubuntu source list (`ubuntu.sources` or the legacy `sources.list` fallback), isolating `librsvg2-bin` and `openscad` installation from optional third-party feeds. The workflow still fails closed if the Ubuntu source list cannot be located; tests are not skipped.


### Pump axial stop / retention implication

The calculated 0.15–1.10 mm rotor-position window has a practical assembly implication: a cover stop located at the original z=0 open-face datum would allow the rotor plate to descend below the 0.15 mm lower bound, losing full axial bearing coverage of the 4.3 mm tube channel. A cover-based stop would need at least 0.15 mm of standoff in this coordinate hypothesis, or the assembly needs a different positive axial locator. The candidate midpoint alone does not hold the rotor in place. The audit reports this minimum standoff, and CI runs the audit as a standalone report after pytest.


### Pump axial-stop bound is directly tested

Added an explicit tolerance-based assertion that `minimum_cover_stop_standoff_mm` is 0.15 mm for the current source parameter set. CI's standalone audit step also prints this value and the `NOT QUALIFIED` banner, so the candidate doesn't silently become a recommended assembly.


## Verified branch milestone — 2026-12-12

**Branch:** review/engineering-baseline
**Head at verification:** 1fc4893b240c478895092671e11adc61d1b6971e
**PR:** #1, open, draft; mergeable at last GitHub status check.
**CI push:** https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48919326937 — all three jobs passed.
**CI PR:** https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48919330898 — all three jobs passed.

### Results on this exact head

- Python: **65 passed**. The suite covers the archived Qwicktrace Gerber X2/Excellon fixture, .gbrjob selection and path-security rules, one-side-per-output guard, negative polarity rejection, merged-drill requirement, CAD STL parsing/topology and pump-audit source arithmetic.
- OpenSCAD 2021.01: **passed**. All configured export modes passed structural mesh checks or were explicitly classified as KNOWN-ISSUE; invalid selectors rejected; the optional platen lockout remained rejected by default and passed only under explicit opt-in.
- PlatformIO: **passed** for environment esp32s3_supermini using board=esp32-s3-devkitc-1. Build reported 22,864 / 327,680 bytes RAM (7.0%) and 305,169 / 3,342,336 bytes flash (9.1%). This is a compile result only—not a hardware upload, and not confirmation of the exact SuperMini PCB revision.
- Pump audit CLI ran after pytest. It reported a candidate stator-inverted rotor Z window of approximately **0.15–1.10 mm**, midpoint **0.625 mm**, minimum cover-stop standoff **0.15 mm**, stator-bore/hub radial clearance **4.1 mm**, cover-aperture/hub clearance **1.5 mm**, and potential arm/cover radial overlap **12.5 mm**. It ends with [NOT QUALIFIED]. This is parameter arithmetic, not a complete 3D collision test or a released pump assembly.
- CAD output continues to report the flipper yoke/combined export and side-station enclosure main export as KNOWN-ISSUE: the flipper mounting plate remains disconnected from the pivot block; the enclosure contains separate pod/support bodies without a verified fastening scheme.

### Current blockers and boundaries

- The original Mars 5 Ultra USB printing test .goo seed has not been supplied. No UVtools command has been executed; no generated GOO, parser round-trip, or layer image is verified.
- The merged Excellon rule is source-reviewed and wrapper-enforced, but actual drill-hole rendering must still be inspected with the seed and known-hit fixture. Effective resist-cure polarity needs a sacrificial coupon.
- The pump offset is only a bounded assembly hypothesis. It omits a positive axial locator, verified cover retention, actual motor shaft projection, actual bearing/tube product dimensions and tolerances, full 3D interference, torque, flow, fatigue and fluid compatibility. Do not print or drive the candidate.
- No printer, vat, carriage, UV, pump, vacuum, motor or servo operation was performed.
- AGENTS.md remains byte-for-byte identical to main. Keep PR #1 draft; do not merge/rebase.



## CAD readiness reporting correction — hosted verification — 2026-12-11

**Implementation commit:** `7ec67002ec74c603fb2ec397791f50cea1652d16`  
**Push CI:** https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48920407015 — all three jobs passed.  
**PR CI:** https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48920410897 — all three jobs passed.

- Python: **66 passed** on both triggers (push 0.46 s; PR 0.82 s).
- OpenSCAD 2021.01: export/topology job passed on both triggers. Normal single-body meshes report `PASS`; the flipper and side-enclosure defects remain `KNOWN-ISSUE`; explicit four-spacer lockout export reports `NOT-QUALIFIED` with per-component bounds and an installation warning; invalid selectors remain rejected.
- PlatformIO: environment `esp32s3_supermini` compiled successfully on both triggers using the provisional `esp32-s3-devkitc-1` board definition. RAM: 22,864 / 327,680 bytes (7.0%); flash: 305,169 / 3,342,336 bytes (9.1%). This is compile-only evidence, not qualification of the exact SuperMini PCB revision or physical hardware.
- The correction changed validator/reporting, tests and documentation only. No CAD geometry, firmware behavior, printer path or actuator behavior changed.
- `AGENTS.md` remains byte-identical to `main`.

PR #1 remains open, draft and mergeable. The GOO seed/runtime validation, physical assembly/metrology, pump retention and full 3D interference, flipper, enclosure fastening, and all physical process qualification gates remain open.


## Constraint-grade Mars 5 Ultra reference model — 2026-12-11

The goal has been clarified: verify physical constraints of the PCB masking fixtures against the actual printer. A complete visual model is not the acceptance target. See docs/PRINTER_CONSTRAINT_EVIDENCE.md for the detailed source register and metrology protocol.

Key findings:
- ELEGOO documents 260 × 268 × 451.5 mm external dimensions, 153.36 × 77.76 × 165 mm build volume, 8520 × 4320 pixels at nominal 18 µm pitch, 0.02 mm stated Z-axis accuracy, and tilt-release. The 153.36 × 77.76 mm nominal active-area calculation is not proof of alignment with vat, FEP, or carriage.
- The official spring replacement procedure shows Z-axis damper, lead-screw nut, limit switch, cantilever/slider fasteners, spring-cable routing and sensor-cable orientation. It provides no hole coordinates or final locating dimensions. Its temporary instruction to place the nut approximately 10 mm from the screw top is followed by lowering/alignment and final tightening; do not treat that temporary setup as an OEM assembly datum.
- One public STEP candidate is a third-party ventilation adapter only (50 × 50 mm fan pattern, 65 × 65 mm reported housing pattern, 60 mm duct, CC-BY-NC-SA as indexed). It is not chassis CAD. Community vat/plate and holder files are STL accessories, not factory parts. No complete Mars 5 Ultra/TL4832 native-CAD assembly or manufacturer dimensioned drawing package was located in this targeted search.
- The official service index and teardown are useful for part hierarchy but not dimensional fit. OEM tilt pivot, angle, linkage, swept volume and external loads remain unknown.

No printer was disassembled or actuated and no physical metrology was performed. Next work: establish independent chassis/LCD/vat/Z-axis/platform/PCB frames; define the physical datum features; obtain repeatable coordinates, dimensions and uncertainty; then implement collision and tolerance checks. Keep the current printer fixture CAD unqualified until those measurements are linked to its parameters.


### Existing functional CAD ↔ physical measurement targets — 2026-12-11

The source audit now maps the current CAD assumptions to concrete measurements: vat jig 236 × 166.7 mm envelope and 212 mm slot pitch; carriage platen 110 × 54 mm post pattern, Ø3.4 mm holes, Ø9.5 mm spring pockets and 12 mm lockout sleeve height; inherited flipper interface; and side-enclosure 118 × 82 × 96 mm external volume. Exact source blob IDs, values and required evidence are listed in docs/PRINTER_CONSTRAINT_EVIDENCE.md. None of these nominal printer-interface values has been measured. The immediate measurement order is vat slots + L↔V transform, carriage posts/spring/load path + L↔P transform, then flipper swept envelope and side-enclosure service/clearance volume.


## Constraint reference-model skeleton — 2026-12-11

Starting head: 53b2c3e07054462d50532c390e3c251435e8b570  
Work scope: non-fabrication geometry/evidence scaffold; no measured transforms or functional fixture geometry changed.

Added:
- cad/mars5_ultra_constraint_model.json with exact Mars 5 Ultra manufacturer-published envelope/build-volume/LCD values, explicit C/L/V/Z/P/B frames, five unpopulated transforms, missing factory geometry inputs, unknown vat/Z motion data and current functional-CAD assumptions with source blob IDs.
- cad/mars5_ultra_constraint_reference.scad with independent exports for the manufacturer external bounding envelope, calculated nominal LCD active-area outline and nominal build-volume envelope. They are in separate local frames and are not assembled.
- scripts/validate_printer_constraints.py with manifest validation, active-area arithmetic, proper-rigid-transform validation (when future measured matrices are added), evidence-record path checks and fail-closed input completeness reporting.
- Python tests for source arithmetic, transform status/uncertainty requirements, assumption labels and blocked fit-input state.
- OpenSCAD validator integration with a dedicated REFERENCE-ONLY status; these reference envelopes cannot be misread as fabrication-ready parts.
- Existing CI integration for manifest audit.

Additional official source findings:
- V4 Mars 5 Ultra user manual: the build plate inserts into a connecting block and the handle locks it; the plate is self-levelling. This identifies the functional coupling, not dimensions.
- ELEGOO replacement build plate page: compatibility with Mars 5 and Mars 5 Ultra, aluminium alloy, self-levelling and quick-release.
- ELEGOO Z motor diagnostic: approximately 4.6 mm lead-screw-to-rear-cover gap as a service troubleshooting reference only. Not a tolerance or CAD datum.

Important service/warranty boundary: the V4 manual warns against user disassembly/modification. Prefer non-destructive measurement and request official service/dimensioned drawings; do not open the printer merely to fill the manifest. Any service-level access requires the owner's explicit decision and appropriate service authorization.

### Verification boundary

The manifest audit checks source data consistency, not physical fit. The check-fit-inputs command exits 2 while transforms, OEM geometry or motion data are missing. A completed input manifest will still not calculate interference because the collision solver is explicitly NOT_IMPLEMENTED. The three OpenSCAD exports are separate local-coordinate reference markers. No printer-relative transform is inferred from their matching dimensions.

No physical measurement, printer disassembly, motion, UV exposure, pump/vacuum actuation or fabrication was performed. Functional CAD values remain ASSUMPTION; all required fit gates remain blocked.


### First hosted CI result for constraint-reference skeleton — 2026-12-12

Implementation commit: 72c3397b76070b4101f899d985207ebe16c3b300

- OpenSCAD export validation passed. The new external-envelope, nominal LCD-area and build-volume exports were each one connected watertight component and printed with REFERENCE-ONLY status. Their bounds were (0,0,0)–(260,268,451.5), (-76.68,-38.88,0)–(76.68,38.88,0.6), and (-76.68,-38.88,0)–(76.68,38.88,165) mm respectively.
- Python compileall passed. Pytest reported 75 tests total: 74 passed, one failed because the new LCD derived-area test compared a binary floating-point product with an exact decimal literal. The production manifest validator already uses tolerance-based arithmetic. The regression now uses math.isclose with zero relative tolerance and 1e-9 mm absolute tolerance. This is a test-only correction; no published values or validator tolerance was weakened.
- PlatformIO was still running at the time this note was written. Recheck hosted job before reporting final run status.
- No PR merge, printer operation, physical measurement, geometry fitting or fabrication was performed.


### Local-frame naming refinement — 2026-12-12

The three static reference exports now have separate plotting frames E (published external envelope), L0 (nominal raster-derived LCD active-area outline) and BV (nominal build volume). These must not be confused with physical chassis frame C or measured LCD frame L. The C datum remains unselected and no transforms among the plotting frames and physical frames are populated. This is a naming/evidence correction; no geometry dimensions or functional fixtures changed.


### Manufacturer service-topology cross-check — 2026-12-11

The constraint evidence register and machine-readable source list now include additional official ELEGOO pages for the Mars 5 Ultra replacement metal tank, release-film-kit replacement, manual leveling, spring replacement, lead-screw-nut replacement and X-axis motor-status service. Added structured observations distinguish:
- vat/tank and inner release-film frame;
- build-plate quick-release and Z-axis service topology;
- X-axis crank and limit-switch relationship.

The most important new caution is that the X-axis service guide names a crank and limit switch for Mars 5 Ultra but does not define the crank-to-vat linkage or prove that its rotation axis is the vat hinge. That relationship remains `UNVERIFIED`. The temporary approximately 10 mm lead-screw-nut reassembly position remains explicitly excluded from CAD datum use.

The new validator checks every service observation's evidence class, registered source IDs, observation text and limits. Regression tests assert that these notes do not populate factory geometry, transforms or motion inputs and do not change the 15-gap fit preflight.

**Hosted verification on the preceding source-model head `be20e743eaebda293a91bb975b532488ec820e11`:**
- Python: 77 passed.
- OpenSCAD: all expected exports/topology classifications passed; reference models remained `REFERENCE-ONLY`.
- PlatformIO: passed, 22,864 / 327,680 RAM bytes (7.0%) and 305,169 / 3,342,336 flash bytes (9.1%); provisional generic ESP32-S3 compile only.

The service-topology changes are source/documentation/validator/test changes only. No local hardware, printer, UV exposure, motion, disassembly, metrology, fabrication or fit test was performed. Re-run hosted CI on the resulting commit before treating the new checks as verified.


### Distributor parts-catalogue cross-reference — 2026-12-11

A public support article from Electus Distribution and a matching Jaycar NZ support article identify Mars 5 Ultra as model code TL4832 (Mars 5 is TL4830) and list replacement parts including VAT KIT 001492, SCREEN KIT 001493, BUILD PLATE KIT 001502, T-TYPE SCREW MOTOR 001489 and X-axis limit-switch wire 001662. The two distributor pages carry substantially matching catalogue content; they are not two independent manufacturer engineering sources. TL4832 is a sales/model code, not a hardware revision.

The drawing-request list should now reference the exact TL4832 service parts, particularly VAT KIT 001492, SCREEN KIT 001493 and BUILD PLATE KIT 001502. Ask ELEGOO for the actual unit's hardware/firmware revision before requesting drawings. These catalogue entries contain no dimensions or tolerances and do not satisfy any of the 15 physical fit-input gaps.


## Preliminary fixture architecture — 2026-12-11

The preferred first demonstrator is now a board-datum cassette K that remains attached to the PCB during bench loading, dispensing, inversion and printer exposure. K has a 3-2-1 board datum; it docks through a separate 3-2-1 joint to a reversible clamp adapter A on the original removable build plate P. A non-printer bench cradle supports loading and inversion. The complete concept, assembly hierarchy, proposed load path, optical stack hypothesis and prototype gates are documented in `docs/PRELIMINARY_FIXTURE_ARCHITECTURE.md`.

Key design boundaries:
- The vat-rim jig and direct-carriage platen remain legacy unqualified concepts; they are not joined or re-dimensioned.
- Do not mount to assumed carriage-post coordinates or replace/bypass factory springs, leveling hardware, the quick-release interface or self-levelling behavior.
- Do not attach a frame to the moving vat, add a second vat hinge, or assume the X-axis crank is the vat pivot.
- No vacuum, pump, servo/flipper, printer connection, Z motion, vat motion or UV exposure is part of this preliminary design.
- The build-plate adapter is a reversible clamp concept only. Its geometry, contact pressure, allowable load and deflection are unknown; it must not be installed until the actual plate is measured and a non-damaging bench fit is demonstrated.
- The board example dimensions previously used by the exploratory flipper are not an approved PCB target. Obtain the exact board outline, thickness, edge plating, component protrusions and clamp/exposure keepouts.

Constraint manifest changes:
- Added proposed, unmeasured cassette frame K.
- Added unset `K_from_B` and `P_from_K` transforms.
- Added a missing geometry gate for the carrier and docking adapter.
- Fit-input preflight is expected to report **18 gaps** instead of 15. This is a deliberate accounting increase, not a loss of evidence or a fit result.

Ordered next work:
1. Obtain the controlled PCB outline/stackup and define safe edge-capture keepouts.
2. Measure an actual spare/removable OEM build plate and the connecting-block interface non-destructively; record raw readings, uncertainty and photos.
3. Prototype K and the bench cradle independently of the printer; measure board reseating and inversion retention.
4. Develop A only if a reversible, non-damaging clamp can preserve OEM quick-release/levelling and acceptable plate flatness.
5. Bench-fit K/A to the removed factory plate, then plan separately authorized static printer clearance and motion-envelope work.
6. Continue the independent UVtools seed/GOO runtime-validation track; do not conflate it with mechanical fit.

No new fabrication geometry, printer measurements, hardware tests or process qualification are claimed by this design turn. Keep PR #1 draft.



## Parametric cassette concept CAD — 2026-12-11

Added `cad/mars5_pcb_carrier_cassette.scad` as an adjustable geometry study for cassette K. It contains a perimeter ring, three separated support shelves intended as Datum A, two fixed left-edge B locator shoulders, one near-edge C locator shoulder, three separate removable top-edge retention clips, and three horizontal side-pusher bore locations (two for B preload, one for C preload). The model includes a transparent/example PCB only in the `export_part=0` assembly preview. The existing CAD CI compiles and checks the cassette frame and clip-set exports.

Example defaults:
- 70 × 50 mm board outline inherited from an earlier exploratory concept input; not the actual target PCB.
- 1.6 mm illustrative board thickness.
- 0.35 mm wall clearance, 5 mm edge keepout, 10 mm frame border, 6 mm shelf overlap, 1.5 mm clip overlap, and 3.2 mm placeholder clip holes.
All are concept parameters or assumptions, not verified dimensions or manufacturing specifications. The document records each value and its evidence state.

The CAD validator now classifies every cassette export as `PRELIMINARY-CONCEPT`, even when the mesh is watertight. It expects one component for the frame and three independent clip bodies. No manufacturing release is implied. The new file models only the pusher bore locations and visual pusher placeholders; no actual screw, insert, contact shoe, preload force or printer-side adapter is selected. The constraint manifest records its path as `concept_model_path` but retains the geometry input status as missing; this does not reduce the 18 fit-input gaps.

Open design issues before any bench prototype:
1. Select a screw/insert and compliant contact-shoe design for the three pusher bores; characterize edge force so the PCB is seated without over-constraint or bowing.
2. Reconcile actual copper, edge plating, components and safe clamp keepout with the clip contact locations.
3. Select a clip fastener/retention method and material from load, cleaning and process requirements.
4. Design the independent bench cradle and catch/containment tray.
5. Only after measuring the original removable build plate, create the reversible adapter A and evaluate its contact pressure and deflection.

No printer adapter, printer-relative dimensions, Z offset, motion envelope, load rating, physical test, material qualification or fabrication authorization was added. The GOO/UVtools seed-validation workstream remains independent.


## Final-head verification — preliminary cassette design — 2026-12-11

Latest implementation head before this handoff refresh: `4d3e6089e794e2a1c166076c4108f88b3ccadb5d` (`test(cad): compile carrier assembly preview in CI`).

Hosted CI run [48942337450](https://github.com/HelaFaye/Mars-5-Ultra-PCB-Masking-WIP/actions/runs/48942337450) completed successfully on that exact head:

- Python: **83 passed**. Constraint-manifest arithmetic passed; the physical fit preflight continues to report **NOT TESTABLE / 18 fit-input gaps**.
- OpenSCAD: passed. Cassette frame export: 1,850 triangles, one watertight connected component. Retention-clip export: 624 triangles, three watertight components. Assembly preview: 3,450 triangles and rendered successfully; its mesh was not assigned topology or fabrication approval. Invalid selector 99 was rejected.
- PlatformIO: passed the repository's generic ESP32-S3 compile target. This remains compile-only, not an exact SuperMini board or hardware qualification.

All cassette CAD outputs remain `PRELIMINARY-CONCEPT`; the assembly view is `PREVIEW-ONLY`. The 70 × 50 × 1.6 mm PCB, edge margins, clearances, clip dimensions and pusher bores remain example/assumption values. The printer-side adapter, fastening/insert design, compliant pusher shoes, bench cradle, materials, force and load ratings remain open. No printer measurement, fabrication, printer installation, motion, vacuum, UV exposure or process qualification occurred.

Next design work:
1. choose a replaceable pusher/contact-shoe concept and a fastener/insert strategy, still as clearly marked placeholders;
2. design the independent bench cradle and liquid catch/containment arrangement;
3. use the actual PCB drawing to replace the example outline/thickness/keepouts when available;
4. only after a removable factory plate is measured, develop the reversible adapter A and test its clamp fit off-printer.

The independent UVtools/GOO runtime-validation workstream remains blocked on a provenance-bearing Mars 5 Ultra seed.
