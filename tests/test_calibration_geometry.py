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


def _runs(image, y, x0, x1):
    """Run-length (value, count) pairs along one row."""
    runs = []
    for x in range(x0, x1):
        value = image.getpixel((x, y))
        if runs and runs[-1][0] == value:
            runs[-1][1] += 1
        else:
            runs.append([value, 1])
    return [tuple(run) for run in runs]


def test_coupon_features_are_exactly_their_nominal_pixel_widths():
    # Audit 2026-12-15: inclusive PIL rectangle ends made the border, QFN pads,
    # exposed pad and outer coupon one pixel (18 um) wider than nominal.
    from PIL import Image, ImageDraw

    px = module.mm_to_px
    image = Image.new("L", (1200, 1200), 0)
    ox = oy = 50
    module.draw_coupon(ImageDraw.Draw(image), ox, oy, 1)

    assert image.getbbox() == (ox, oy, ox + px(18.0), oy + px(18.0))
    assert _runs(image, oy + px(9.0), ox, ox + 40)[0] == (255, px(0.25))

    pad_row = oy + px(14.0) - px(2.2) - px(0.4)
    qfn_runs = _runs(image, pad_row, ox + px(3.5), ox + px(7.5))
    pads = [count for value, count in qfn_runs if value == 255]
    spaces = [count for value, count in qfn_runs[1:-1] if value == 0]
    assert pads == [px(0.25)] * 6
    assert spaces == [px(0.50) - px(0.25)] * 5

    epad = [count for value, count in _runs(image, oy + px(14.0), ox + px(3.5), ox + px(7.5)) if value == 255]
    assert epad == [2 * px(1.6)]

    bar = max(2, px(3 * 0.0254))
    bar_runs = _runs(image, oy + px(7.0), ox + px(1.5), ox + px(1.5) + 6 * bar)
    assert bar_runs[:5] == [(255, bar), (0, bar), (255, bar), (0, bar), (255, bar)]
