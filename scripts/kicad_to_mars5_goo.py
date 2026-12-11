#!/usr/bin/env python3
"""Convert a board-sized KiCad SVG into a single-layer Mars 5 Ultra .goo file.

Raster contract: SVG transparency is composited onto white; white means LCD-on,
black means LCD-off. --invert swaps those states. Physical resist polarity is
not qualified by this script.
"""
from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

LCD_WIDTH_PX = 8520
LCD_HEIGHT_PX = 4320
PIXEL_MM = 0.018
DPI = 25.4 / PIXEL_MM


def mm_to_px(mm: float) -> int:
    """Convert a non-negative millimetre coordinate to the nearest LCD pixel."""
    if not math.isfinite(mm) or mm < 0:
        raise ValueError("millimetre values must be finite and non-negative")
    return int(math.floor(mm / PIXEL_MM + 0.5))


def uvtools_command() -> str:
    """Find the current UVtools CLI, preferring its documented command name."""
    for name in ("UVtoolsCmd", "uvtools"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("UVtools CLI not found; install a supported build and record its version")


def rasterize_svg(svg_path: Path, output_png: Path) -> None:
    """Rasterize while preserving alpha; do not flatten transparency to black."""
    subprocess.run(
        ["rsvg-convert", "-d", str(DPI), "-p", str(DPI), "-o", str(output_png), str(svg_path)],
        check=True,
    )


def normalize_artwork_image(raw_image: Image.Image, invert: bool = False) -> Image.Image:
    """Return a binary L mask; transparent SVG pixels become white (LCD-on)."""
    rgba = raw_image.convert("RGBA")
    white_background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    opaque = Image.alpha_composite(white_background, rgba)
    grayscale = opaque.convert("L")
    binary = grayscale.point(lambda value: 255 if value > 127 else 0)
    return ImageOps.invert(binary) if invert else binary


def build_lcd_canvas(
    board_mask: Image.Image,
    *,
    board_width_mm: float,
    board_height_mm: float,
    offset_x_mm: float,
    offset_y_mm: float,
    mirror_x: bool = False,
) -> Image.Image:
    """Place an exact board-sized raster using the LCD active-area front-left datum.

    Board X increases right and board Y increases away from the operator. SVG
    row zero is the board's far edge, so its top row is placed at
    LCD_HEIGHT - front_offset_y - board_height.
    """
    if not math.isfinite(board_width_mm) or board_width_mm <= 0:
        raise ValueError("board width must be finite and positive")
    if not math.isfinite(board_height_mm) or board_height_mm <= 0:
        raise ValueError("board height must be finite and positive")
    if not math.isfinite(offset_x_mm) or offset_x_mm < 0:
        raise ValueError("X offset must be finite and non-negative")
    if not math.isfinite(offset_y_mm) or offset_y_mm < 0:
        raise ValueError("Y offset must be finite and non-negative")

    board_width_px = mm_to_px(board_width_mm)
    board_height_px = mm_to_px(board_height_mm)
    if board_width_px < 1 or board_height_px < 1:
        raise ValueError("board dimensions must span at least one LCD pixel")

    mask = board_mask.convert("L")
    if mask.size != (board_width_px, board_height_px):
        raise ValueError(
            f"SVG raster is {mask.width}x{mask.height}px; declared board size requires "
            f"{board_width_px}x{board_height_px}px at {PIXEL_MM:g} mm/pixel. "
            "Do not stretch or silently crop registered artwork."
        )

    paste_x = mm_to_px(offset_x_mm)
    paste_y = LCD_HEIGHT_PX - board_height_px - mm_to_px(offset_y_mm)
    if (
        paste_x + board_width_px > LCD_WIDTH_PX
        or paste_y < 0
        or paste_y + board_height_px > LCD_HEIGHT_PX
    ):
        raise ValueError(
            f"Board placement exceeds active LCD area "
            f"({LCD_WIDTH_PX * PIXEL_MM:.2f} x {LCD_HEIGHT_PX * PIXEL_MM:.2f} mm)"
        )

    if mirror_x:
        mask = ImageOps.mirror(mask)

    canvas = Image.new("L", (LCD_WIDTH_PX, LCD_HEIGHT_PX), 0)
    canvas.paste(mask, (paste_x, paste_y))
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert a board-sized KiCad SVG to a Mars 5 Ultra .goo exposure image"
    )
    parser.add_argument("svg", help="Input SVG cropped to the exact physical board outline")
    parser.add_argument("-o", "--output", default="pcb_exposure.goo", help="Output .goo file")
    parser.add_argument("-t", "--time", type=float, default=8.0, help="Exposure time in seconds")
    parser.add_argument(
        "--light-off", type=float, default=0.0,
        help="Non-zero value disabled until native .goo format support is verified",
    )
    parser.add_argument("--board-width-mm", type=float, required=True, help="Physical PCB width")
    parser.add_argument("--board-height-mm", type=float, required=True, help="Physical PCB height")
    parser.add_argument(
        "--bottom", action="store_true",
        help="Mirror X in the board frame; physical bottom-side orientation is not qualified",
    )
    parser.add_argument(
        "--invert", action="store_true",
        help="Swap LCD-on and LCD-off polarity; confirm with a sacrificial coupon",
    )
    parser.add_argument(
        "--offset-x", type=float, default=0.0,
        help="Board front-left X offset from LCD active-area front-left datum (mm)",
    )
    parser.add_argument(
        "--offset-y", type=float, default=0.0,
        help="Board front-left Y offset from LCD active-area front-left datum (mm)",
    )
    args = parser.parse_args()

    svg_path = Path(args.svg).resolve()
    if not svg_path.is_file():
        parser.error(f"SVG file not found: {svg_path}")
    if not math.isfinite(args.time) or args.time <= 0:
        parser.error("Exposure time must be a finite positive number")
    if not math.isfinite(args.light_off) or args.light_off < 0:
        parser.error("Light-off delay must be finite and non-negative")
    if args.light_off != 0:
        parser.error("Non-zero light-off delay is disabled until .goo format support is verified")

    try:
        with tempfile.TemporaryDirectory(prefix="mars5-exposure-") as tmpdir:
            tmp = Path(tmpdir)
            raw_png = tmp / "artwork.png"
            slice_dir = tmp / "slices"
            slice_dir.mkdir()

            rasterize_svg(svg_path, raw_png)
            with Image.open(raw_png) as raw_image:
                board_mask = normalize_artwork_image(raw_image, invert=args.invert)

            canvas = build_lcd_canvas(
                board_mask,
                board_width_mm=args.board_width_mm,
                board_height_mm=args.board_height_mm,
                offset_x_mm=args.offset_x,
                offset_y_mm=args.offset_y,
                mirror_x=args.bottom,
            )
            canvas.save(slice_dir / "0000.png", "PNG")

            out_goo = Path(args.output).resolve()
            subprocess.run(
                [
                    uvtools_command(), "convert", str(slice_dir), "goo", str(out_goo),
                    "--resolution", f"{LCD_WIDTH_PX}x{LCD_HEIGHT_PX}",
                    "--pixel-size", "18", "--layer-height", "0.05",
                    "--bottom-layers", "1", "--bottom-exposure", str(args.time),
                    "--exposure", str(args.time),
                ],
                check=True,
            )
            print(
                f"Generated {out_goo}. Raster contract: white=LCD-on, black=LCD-off"
                + (" (inverted)" if args.invert else "")
                + ". Verify polarity, orientation and .goo settings before exposure."
            )
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(f"Exposure preparation failed: {exc}")


if __name__ == "__main__":
    main()
