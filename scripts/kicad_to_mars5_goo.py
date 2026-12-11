#!/usr/bin/env python3
import argparse, math, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageOps

LCD_WIDTH_PX = 8520
LCD_HEIGHT_PX = 4320
PIXEL_MM = 0.018
DPI = 25.4 / PIXEL_MM

def uvtools_command() -> str:
    """Find the current UVtools CLI, preferring its documented command name."""
    for name in ("UVtoolsCmd", "uvtools"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("UVtools CLI not found; install a supported UVtoolsCmd build and record its version")

def main():
    parser = argparse.ArgumentParser(description="Convert KiCad SVG to Mars 5 Ultra .goo exposure image")
    parser.add_argument("svg", help="Input KiCad SVG (board area only, black and white)")
    parser.add_argument("-o", "--output", default="pcb_exposure.goo", help="Output .goo file")
    parser.add_argument("-t", "--time", type=float, default=8.0, help="Exposure time in seconds")
    parser.add_argument("--light-off", type=float, default=0.0, help="Non-zero value disabled until format support is verified")
    parser.add_argument("--bottom", action="store_true", help="Mirror horizontally for bottom layer")
    parser.add_argument("--invert", action="store_true", help="Invert polarity")
    parser.add_argument("--offset-x", type=float, default=0.0, help="X offset from front-left stop (mm)")
    parser.add_argument("--offset-y", type=float, default=0.0, help="Y offset from front-left stop (mm)")
    args = parser.parse_args()
    svg_path = Path(args.svg).resolve()
    if not svg_path.is_file():
        parser.error(f"SVG file not found: {svg_path}")
    if not math.isfinite(args.time) or args.time <= 0:
        parser.error("Exposure time must be a finite positive number")
    if not math.isfinite(args.light_off) or args.light_off < 0:
        parser.error("Light-off delay must be finite and non-negative")
    if args.light_off != 0:
        parser.error("Non-zero light-off delay is disabled: previous fixed-offset .goo mutation is not format-verified")
    if not math.isfinite(args.offset_x) or not math.isfinite(args.offset_y):
        parser.error("Offsets must be finite numbers")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        raw_png = tmp / "raw.png"
        slice_dir = tmp / "slices"
        slice_dir.mkdir()
        subprocess.run(["rsvg-convert", "-d", str(DPI), "-p", str(DPI), "-b", "black", "-o", str(raw_png), str(svg_path)], check=True)
        img = Image.open(raw_png).convert("L")
        if args.invert:
            img = ImageOps.invert(img)
        img = img.point(lambda p: 255 if p > 127 else 0)
        if args.bottom:
            img = ImageOps.mirror(img)
        canvas = Image.new("L", (LCD_WIDTH_PX, LCD_HEIGHT_PX), 0)
        paste_x = int(round(args.offset_x / PIXEL_MM))
        paste_y = LCD_HEIGHT_PX - img.height - int(round(args.offset_y / PIXEL_MM))
        if paste_x < 0 or paste_y < 0 or paste_x + img.width > LCD_WIDTH_PX or paste_y + img.height > LCD_HEIGHT_PX:
            raise ValueError("Board exceeds Mars 5 Ultra 153.36 x 77.76 mm LCD bounds")
        canvas.paste(img, (paste_x, paste_y))
        canvas.save(slice_dir / "0000.png", "PNG")
        out_goo = Path(args.output).resolve()
        subprocess.run([
            uvtools_command(), "convert", str(slice_dir), "goo", str(out_goo),
            "--resolution", f"{LCD_WIDTH_PX}x{LCD_HEIGHT_PX}",
            "--pixel-size", "18", "--layer-height", "0.05",
            "--bottom-layers", "1", "--bottom-exposure", str(args.time), "--exposure", str(args.time)
        ], check=True)
        print(f"Generated {out_goo}. Light-off delay was not modified; verify native file settings in UVtools.")

if __name__ == "__main__":
    main()
