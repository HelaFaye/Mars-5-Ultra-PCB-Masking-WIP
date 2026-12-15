"""qemu_firmware_smoke.py without QEMU: image merging, VCD parsing and the safe-output checks."""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "qemu_firmware_smoke.py"
spec = importlib.util.spec_from_file_location("qemu_firmware_smoke", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

MB = 1 << 20

# The logic-analyzer VCD from a qemu_esp32 run of the canonical firmware on 2026-12-15
# (esp32s3-devkitc, la-pins=0x7fe): EN (GPIO10, wire '+') goes high, then the pulled-up
# button inputs GPIO4-7 and GPIO9; STEP, DIR and vacuum never change.
CAPTURED_VCD = """\
$version qemu esp32s3.gpio logic analyzer $end
$timescale 1 ns $end
$scope module esp32s3 $end
$var wire 1 " GPIO1 $end
$var wire 1 # GPIO2 $end
$var wire 1 $ GPIO3 $end
$var wire 1 % GPIO4 $end
$var wire 1 & GPIO5 $end
$var wire 1 ' GPIO6 $end
$var wire 1 ( GPIO7 $end
$var wire 1 ) GPIO8 $end
$var wire 1 * GPIO9 $end
$var wire 1 + GPIO10 $end
$upscope $end
$enddefinitions $end
#0
$dumpvars
0"
0#
0$
0%
0&
0'
0(
0)
0*
0+
$end
#427917985
1+
#494656386
1%
#494806285
1&
#494856512
1'
#494901976
1(
#494947325
1*
#3563783707
"""

GOOD_LOG = """\
ESP-ROM:esp32s3-20210327
rst:0x1 (POWERON),boot:0x4 (SPI_FLASH_BOOT)
ESP-ROM:esp32s3-20210327
rst:0x1 (POWERON),boot:0x4 (SPI_FLASH_BOOT)
[INFO] No stored pump calibration; defaults loaded in RAM.
Mars 5 Ultra PCB station controller
[SAFE] Network services are not compiled into this baseline.
[SAFE] Actuator enable is hard-disabled; no pump, vacuum, or servo command is accepted.
[INFO] Firmware compilation does not qualify the board pinout or external wiring.
"""


def header(size_code: int) -> bytes:
    return bytes([0xE9, 0x03, 0x02, (size_code << 4) | 0x0F])


# ---------------------------------------------------------------------------------------
# Contract with the firmware source

def test_pin_constants_match_canonical_firmware():
    source = (ROOT / "firmware" / "platformio" / "src" / "main.cpp").read_text()
    pins = dict(re.findall(r"constexpr uint8_t (\w+) = (\d+);", source))
    assert int(pins["step"]) == module.PIN_STEP
    assert int(pins["direction"]) == module.PIN_DIR
    assert int(pins["vacuumOutput"]) == module.PIN_VACUUM
    assert int(pins["enable"]) == module.PIN_ENABLE
    for pin in (module.PIN_STEP, module.PIN_DIR, module.PIN_VACUUM, module.PIN_ENABLE):
        assert module.LA_PINS_MASK >> pin & 1


def test_required_banner_lines_are_printed_by_the_firmware():
    source = (ROOT / "firmware" / "platformio" / "src" / "main.cpp").read_text()
    for line in module.REQUIRED_LINES:
        assert f'"{line}"' in source


def test_firmware_drives_safe_outputs_before_serial_delay_and_nvs():
    source = (ROOT / "firmware" / "platformio" / "src" / "main.cpp").read_text()
    body = source[source.index("void setup() {"):]
    first_call = re.search(r"^\s+(\w+)\(", body.split("\n", 1)[1], re.M).group(1)
    assert first_call == "forceSafeOutputs"


# ---------------------------------------------------------------------------------------
# Image merging

def test_image_flash_size_from_bootloader_header():
    assert module.image_flash_size(header(2)) == 4 * MB
    assert module.image_flash_size(header(3)) == 8 * MB
    assert module.image_flash_size(b"\x00\x03\x02\x3f") is None


def test_merge_places_images_in_an_erased_chip_of_the_header_size():
    boot = header(3) + b"\x01" * 12
    merged = module.merge_images([(0x10000, b"APP"), (0x0, boot), (0x8000, b"PT")])
    assert len(merged) == 8 * MB
    assert merged[:16] == boot
    assert merged[16:0x8000] == b"\xff" * (0x8000 - 16)
    assert merged[0x8000:0x8002] == b"PT"
    assert merged[0x10000:0x10003] == b"APP"
    assert merged[-1:] == b"\xff"


def test_merge_override_and_refusals():
    assert len(module.merge_images([(0, header(3))], 16 * MB)) == 16 * MB
    with pytest.raises(ValueError, match="no ESP bootloader header"):
        module.merge_images([(0x1000, b"x")])
    with pytest.raises(ValueError, match="overlaps"):
        module.merge_images([(0, header(2) + b"x" * 0x9000), (0x8000, b"PT")])
    with pytest.raises(ValueError, match="past the 4 MB chip"):
        module.merge_images([(0, header(2)), (4 * MB - 1, b"xy")])
    with pytest.raises(ValueError, match="2/4/8/16 MB"):
        module.merge_images([(0, header(5))])


def test_images_from_platformio_metadata(tmp_path):
    metadata = {"esp32s3_supermini": {
        "prog_path": str(tmp_path / "firmware.elf"),
        "extra": {"flash_images": [
            {"offset": "0x0000", "path": str(tmp_path / "bootloader.bin")},
            {"offset": "0x8000", "path": str(tmp_path / "partitions.bin")},
            {"offset": "0xe000", "path": str(tmp_path / "boot_app0.bin")},
        ]},
    }}
    images = module.images_from_metadata(json.loads(json.dumps(metadata)), "esp32s3_supermini")
    assert images[-1] == (0x10000, tmp_path / "firmware.bin")
    assert [offset for offset, _ in images] == [0x0, 0x8000, 0xE000, 0x10000]
    metadata["esp32s3_supermini"]["extra"]["application_offset"] = "0x20000"
    assert module.images_from_metadata(metadata, "esp32s3_supermini")[-1][0] == 0x20000
    with pytest.raises(ValueError, match="not in PlatformIO metadata"):
        module.images_from_metadata(metadata, "other")


# ---------------------------------------------------------------------------------------
# VCD parsing and evaluation

def test_parse_captured_vcd():
    wires = module.parse_vcd(CAPTURED_VCD)
    assert set(wires) == {f"GPIO{n}" for n in range(1, 11)}
    assert wires["GPIO10"] == {"initial": "0", "edges": [(427917985, "1")]}
    assert wires["GPIO1"] == {"initial": "0", "edges": []}
    assert module.final_level(wires["GPIO4"]) == "1"


def test_captured_run_passes():
    report = module.evaluate(GOOD_LOG, module.parse_vcd(CAPTURED_VCD), alive=True)
    assert report["pass"], report["checks"]
    assert report["en_first_high_ns"] == 427917985
    assert report["evidence_level"].startswith("SIMULATED")


@pytest.mark.parametrize("wire,pin", [('"', 1), ("#", 2), (")", 8)])
def test_any_actuator_output_going_high_fails(wire, pin):
    vcd = CAPTURED_VCD.replace("#3563783707", f"#500000000\n1{wire}\n#500001000\n0{wire}\n#3563783707")
    report = module.evaluate(GOOD_LOG, module.parse_vcd(vcd), alive=True)
    failed = [c["check"] for c in report["checks"] if not c["pass"]]
    assert failed == [f"GPIO{pin} ({ {1: 'STEP', 2: 'DIR', 8: 'vacuum'}[pin] }) never driven high"]


def test_enable_dropping_low_after_high_fails():
    vcd = CAPTURED_VCD.replace("#3563783707", "#600000000\n0+\n#600001000\n1+\n#3563783707")
    report = module.evaluate(GOOD_LOG, module.parse_vcd(vcd), alive=True)
    assert not report["pass"]
    assert "falls after high=1" in [c for c in report["checks"] if "GPIO10" in c["check"]][0]["detail"]


def test_enable_never_driven_fails():
    vcd = CAPTURED_VCD.replace("#427917985\n1+\n", "")
    assert not module.evaluate(GOOD_LOG, module.parse_vcd(vcd), alive=True)["pass"]


def test_missing_vcd_fails_closed():
    report = module.evaluate(GOOD_LOG, {}, alive=True)
    assert not report["pass"]
    assert sum(not c["pass"] for c in report["checks"]) == 4


@pytest.mark.parametrize("log", [
    GOOD_LOG.replace("[SAFE] Network services are not compiled into this baseline.\n", ""),
    GOOD_LOG + "assert failed: 0x42009efb\nBacktrace: 0x4037cb99:0x3fceb0f0\n",
    "E (152) spi_flash: Detected size(4096k) smaller than the size in the binary image header(8192k). Probe failed.\n" + GOOD_LOG,
    GOOD_LOG + "Guru Meditation Error: Core  1 panic'ed (LoadProhibited).\n",
    GOOD_LOG + "rst:0xc (RTC_SW_CPU_RST),boot:0x8\n",
])
def test_serial_failures_fail(log):
    assert not module.evaluate(log, module.parse_vcd(CAPTURED_VCD), alive=True)["pass"]


def test_qemu_exit_during_window_fails():
    assert not module.evaluate(GOOD_LOG, module.parse_vcd(CAPTURED_VCD), alive=False)["pass"]


def test_firmware_profile_is_4mb_and_ci_boots_the_supermini_model():
    # 2026-12-15: the 8 MB DevKitC-1-N8 default aborted at boot on a 4 MB SuperMini.
    ini = (ROOT / "firmware" / "platformio" / "platformio.ini").read_text()
    settings = dict(
        (key.strip(), value.strip())
        for key, value in re.findall(r"^([\w.]+)\s*=\s*(.+)$", ini, re.M)
    )
    assert settings["board_upload.flash_size"] == "4MB"
    assert int(settings["board_upload.maximum_size"]) == 4 * MB
    assert settings["board_build.partitions"] == "default.csv"
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "--board esp32s3-supermini" in workflow


# Logic-analyzer captures with the board EN pull-up modelled (qemu_esp32 f00974f,
# esp32s3-supermini, 2026-12-15). The pull applies at 0 ns, just after the analyzer
# opens. The former forceSafeOutputs() (pinMode before digitalWrite) drove EN low for
# ~0.94 ms; the fixed one latches EN high first and never drives it low.
_HEADER = CAPTURED_VCD.split("#427917985")[0].rsplit("$dumpvars", 1)[0]
_DUMP = "$dumpvars\n" + "".join(f"0{c}\n" for c in "\"#$%&'()*+") + "$end\n"
PULLUP_OLD_FIRMWARE_VCD = _HEADER + _DUMP + """1+
#437163055
0+
#438106149
1+
#505473414
1%
#505660260
1&
#505742679
1'
#505783121
1(
#505818491
1*
#3557079905
"""
PULLUP_FIXED_FIRMWARE_VCD = _HEADER + _DUMP + """1+
#469032865
1%
#469217451
1&
#469274703
1'
#469318449
1(
#469386570
1*
#3560398896
"""


def test_pullup_capture_of_fixed_firmware_passes_power_on_check():
    report = module.evaluate(GOOD_LOG, module.parse_vcd(PULLUP_FIXED_FIRMWARE_VCD), alive=True, en_pullup=True)
    assert report["pass"], report["checks"]
    assert report["en_pullup_modelled"] is True
    names = [c["check"] for c in report["checks"]]
    assert "GPIO10 (driver EN) high from power-on with the board pull-up" in names


def test_pullup_capture_of_former_firmware_shows_the_enable_glitch():
    report = module.evaluate(GOOD_LOG, module.parse_vcd(PULLUP_OLD_FIRMWARE_VCD), alive=True, en_pullup=True)
    assert not report["pass"]
    power_on = [c for c in report["checks"] if "board pull-up" in c["check"]][0]
    assert not power_on["pass"]
    assert "first at 437163055 ns" in power_on["detail"]


def test_power_on_check_needs_the_pullup_level_at_zero():
    # Without a board pull EN reads 0 until firmware drives it: the stricter check fails,
    # while the firmware-only check (en_pullup=False) still passes.
    wires = module.parse_vcd(CAPTURED_VCD)
    assert module.evaluate(GOOD_LOG, wires, alive=True)["pass"]
    assert not module.evaluate(GOOD_LOG, wires, alive=True, en_pullup=True)["pass"]


def test_firmware_latches_enable_high_before_enabling_the_output():
    source = (ROOT / "firmware" / "platformio" / "src" / "main.cpp").read_text()
    body = source[source.index("void forceSafeOutputs() {"):]
    body = body[:body.index("\n}\n")]
    latch = body.index("gpio_set_level(static_cast<gpio_num_t>(pins::enable), 1)")
    assert latch < body.index("pinMode(pins::enable, OUTPUT)")


def test_ci_models_the_board_enable_pullup():
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "--en-pull none" not in workflow
    script = SCRIPT.read_text()
    assert 'default="up"' in script and "esp32s3.pin-link,pin={PIN_ENABLE},pull=up" in script
