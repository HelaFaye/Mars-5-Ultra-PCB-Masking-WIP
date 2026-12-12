import importlib.util
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "generate_native_cal_goo.py"
spec = importlib.util.spec_from_file_location("generate_native_cal_goo", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

@pytest.mark.parametrize("zones", [4, 6, 8])
def test_calibration_canvas_has_expected_dimensions_and_each_coupon_is_inside(zones):
    image = module.build_calibration_canvas(zones=zones, y_offset_mm=6.0)
    assert image.size == (8520, 4320)
    assert image.getbbox() is not None
    zone_width = module.LCD_WIDTH_PX // zones
    coupon_width = module.mm_to_px(18.0)
    origin_y = module.LCD_HEIGHT_PX - module.mm_to_px(24.0)
    for zone in range(zones):
        origin_x = zone * zone_width + zone_width // 2 - coupon_width // 2
        assert origin_x >= 0
        assert origin_x + coupon_width <= module.LCD_WIDTH_PX
        assert image.getpixel((origin_x, origin_y)) == 255

@pytest.mark.parametrize("offset", [-0.01, 59.77, float("nan"), float("inf")])
def test_calibration_canvas_rejects_out_of_range_or_non_finite_offsets(offset):
    with pytest.raises(ValueError):
        module.build_calibration_canvas(zones=6, y_offset_mm=offset)

def test_calibration_canvas_rejects_unsupported_zone_count():
    with pytest.raises(ValueError):
        module.build_calibration_canvas(zones=5, y_offset_mm=6.0)
