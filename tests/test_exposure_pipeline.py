from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "kicad_to_mars5_goo.py"
spec = importlib.util.spec_from_file_location("kicad_to_mars5_goo", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def test_transparent_background_and_black_artwork_remain_distinct():
    raw = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    ImageDraw.Draw(raw).rectangle((2, 2, 5, 5), fill=(0, 0, 0, 255))
    mask = module.normalize_artwork_image(raw)
    assert mask.mode == "L"
    assert mask.getpixel((0, 0)) == 255
    assert mask.getpixel((3, 3)) == 0


def test_invert_swaps_lcd_on_and_lcd_off_polarity():
    raw = Image.new("RGBA", (3, 3), (0, 0, 0, 0))
    ImageDraw.Draw(raw).point((1, 1), fill=(0, 0, 0, 255))
    normal = module.normalize_artwork_image(raw)
    inverted = module.normalize_artwork_image(raw, invert=True)
    assert (normal.getpixel((0, 0)), normal.getpixel((1, 1))) == (255, 0)
    assert (inverted.getpixel((0, 0)), inverted.getpixel((1, 1))) == (0, 255)


def test_board_origin_and_front_edge_offset_map_to_expected_pixels():
    board = Image.new("L", (3, 2), 255)
    board.putpixel((0, 0), 0)
    canvas = module.build_lcd_canvas(
        board,
        board_width_mm=3 * module.PIXEL_MM,
        board_height_mm=2 * module.PIXEL_MM,
        offset_x_mm=module.PIXEL_MM,
        offset_y_mm=2 * module.PIXEL_MM,
    )
    top = module.LCD_HEIGHT_PX - 2 - 2
    assert canvas.getpixel((1, top)) == 0
    assert canvas.getpixel((2, top)) == 255
    assert canvas.getpixel((1, top + 1)) == 255
    assert canvas.getpixel((0, 0)) == 0


def test_bottom_side_option_mirrors_x_only():
    board = Image.new("L", (3, 2), 0)
    board.putpixel((0, 0), 255)
    normal = module.build_lcd_canvas(
        board, board_width_mm=3 * module.PIXEL_MM,
        board_height_mm=2 * module.PIXEL_MM, offset_x_mm=0, offset_y_mm=0,
    )
    mirrored = module.build_lcd_canvas(
        board, board_width_mm=3 * module.PIXEL_MM,
        board_height_mm=2 * module.PIXEL_MM, offset_x_mm=0, offset_y_mm=0,
        mirror_x=True,
    )
    top = module.LCD_HEIGHT_PX - 2
    assert normal.getpixel((0, top)) == 255
    assert mirrored.getpixel((2, top)) == 255
    assert mirrored.getpixel((0, top)) == 0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"board_width_mm": 0, "board_height_mm": 1, "offset_x_mm": 0, "offset_y_mm": 0},
        {"board_width_mm": 1, "board_height_mm": float("nan"), "offset_x_mm": 0, "offset_y_mm": 0},
        {"board_width_mm": 1, "board_height_mm": 1, "offset_x_mm": -0.01, "offset_y_mm": 0},
        {"board_width_mm": 1, "board_height_mm": 1, "offset_x_mm": 0, "offset_y_mm": float("inf")},
    ],
)
def test_invalid_board_geometry_is_rejected(kwargs):
    with pytest.raises(ValueError):
        module.build_lcd_canvas(Image.new("L", (1, 1)), **kwargs)


def test_board_raster_size_must_match_physical_board_dimensions():
    with pytest.raises(ValueError, match="Do not stretch"):
        module.build_lcd_canvas(
            Image.new("L", (10, 10)), board_width_mm=1.0,
            board_height_mm=1.0, offset_x_mm=0, offset_y_mm=0,
        )


def test_board_must_fit_within_lcd_active_area():
    with pytest.raises(ValueError, match="exceeds"):
        module.build_lcd_canvas(
            Image.new("L", (100, 100)),
            board_width_mm=100 * module.PIXEL_MM,
            board_height_mm=100 * module.PIXEL_MM,
            offset_x_mm=module.LCD_WIDTH_PX * module.PIXEL_MM,
            offset_y_mm=0,
        )


@pytest.mark.skipif(shutil.which("rsvg-convert") is None, reason="librsvg renderer unavailable")
def test_librsvg_transparent_svg_fixture_preserves_artwork_alpha(tmp_path):
    svg = tmp_path / "alpha-fixture.svg"
    png = tmp_path / "alpha-fixture.png"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="2mm" height="2mm" viewBox="0 0 2 2">'
        '<rect x="0.5" y="0.5" width="1" height="1" fill="#000000"/>'
        '</svg>',
        encoding="utf-8",
    )
    module.rasterize_svg(svg, png)
    with Image.open(png) as raw:
        mask = module.normalize_artwork_image(raw)
    assert mask.getpixel((5, 5)) == 255
    assert mask.getpixel((mask.width // 2, mask.height // 2)) == 0
