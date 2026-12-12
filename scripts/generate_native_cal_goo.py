"""Generate an LCD-sized calibration-coupon PNG reference; this does not encode .goo files."""
#!/usr/bin/env python3
import argparse, math
from pathlib import Path
from PIL import Image, ImageDraw

LCD_WIDTH_PX = 8520
LCD_HEIGHT_PX = 4320
PIXEL_MM = 0.018

def mm_to_px(mm):
    return int(round(mm / PIXEL_MM))

def draw_coupon(draw, origin_x, origin_y, zone_num):
    w_px, h_px, b_px = mm_to_px(18.0), mm_to_px(18.0), mm_to_px(0.25)
    draw.rectangle([origin_x, origin_y, origin_x + w_px, origin_y + b_px], fill=255)
    draw.rectangle([origin_x, origin_y + h_px - b_px, origin_x + w_px, origin_y + h_px], fill=255)
    draw.rectangle([origin_x, origin_y, origin_x + b_px, origin_y + h_px], fill=255)
    draw.rectangle([origin_x + w_px - b_px, origin_y, origin_x + w_px, origin_y + h_px], fill=255)
    for n in range(zone_num):
        nx = origin_x + mm_to_px(1.5 + n * 1.6)
        ny = origin_y + mm_to_px(1.0)
        draw.rectangle([nx, ny, nx + mm_to_px(0.9), ny + mm_to_px(1.5)], fill=255)
    cur_x = origin_x + mm_to_px(1.5)
    bar_y0, bar_y1 = origin_y + mm_to_px(3.5), origin_y + mm_to_px(10.5)
    for mil in [3, 4, 5, 6, 8, 10]:
        bar_px = max(2, mm_to_px(mil * 0.0254))
        for _ in range(3):
            draw.rectangle([cur_x, bar_y0, cur_x + bar_px - 1, bar_y1], fill=255)
            cur_x += bar_px * 2
        cur_x += mm_to_px(0.6)
    qfn_cx, qfn_cy = origin_x + mm_to_px(5.5), origin_y + mm_to_px(14.0)
    pitch_px, pad_w_px, pad_l_px, span_px = mm_to_px(0.50), mm_to_px(0.25), mm_to_px(0.85), mm_to_px(2.2)
    for i in range(-2, 4):
        off = i * pitch_px - pitch_px // 2
        draw.rectangle([qfn_cx + off - pad_w_px//2, qfn_cy - span_px - pad_l_px, qfn_cx + off + pad_w_px//2, qfn_cy - span_px], fill=255)
        draw.rectangle([qfn_cx + off - pad_w_px//2, qfn_cy + span_px, qfn_cx + off + pad_w_px//2, qfn_cy + span_px + pad_l_px], fill=255)
        draw.rectangle([qfn_cx - span_px - pad_l_px, qfn_cy + off - pad_w_px//2, qfn_cx - span_px, qfn_cy + off + pad_w_px//2], fill=255)
        draw.rectangle([qfn_cx + span_px, qfn_cy + off - pad_w_px//2, qfn_cx + span_px + pad_l_px, qfn_cy + off + pad_w_px//2], fill=255)
    epad_px = mm_to_px(1.6)
    draw.rectangle([qfn_cx - epad_px, qfn_cy - epad_px, qfn_cx + epad_px, qfn_cy + epad_px], fill=255)
    blk_x0, blk_y0, blk_x1, blk_y1 = origin_x + mm_to_px(10.5), origin_y + mm_to_px(11.5), origin_x + mm_to_px(16.5), origin_y + mm_to_px(16.5)
    draw.rectangle([blk_x0, blk_y0, blk_x1, blk_y1], fill=255)
    gap_y = blk_y0 + mm_to_px(0.8)
    for mil in [3, 4, 5, 6, 8]:
        g_px = max(2, mm_to_px(mil * 0.0254))
        draw.rectangle([blk_x0 + mm_to_px(0.5), gap_y, blk_x1 - mm_to_px(0.5), gap_y + g_px - 1], fill=0)
        gap_y += g_px + mm_to_px(0.55)

def build_calibration_canvas(zones: int = 6, y_offset_mm: float = 6.0):
    """Build the full LCD-sized calibration image without invoking UVtools."""
    if zones not in (4, 6, 8):
        raise ValueError("zones must be one of 4, 6, or 8")
    if (
        not math.isfinite(y_offset_mm)
        or y_offset_mm < 0
        or y_offset_mm > (LCD_HEIGHT_PX * PIXEL_MM - 18.0)
    ):
        raise ValueError("y_offset_mm places the 18 mm coupon outside the active LCD area")

    canvas = Image.new("L", (LCD_WIDTH_PX, LCD_HEIGHT_PX), 0)
    draw = ImageDraw.Draw(canvas)
    zone_width_px = LCD_WIDTH_PX // zones
    coupon_width_px = mm_to_px(18.0)
    origin_y = LCD_HEIGHT_PX - mm_to_px(y_offset_mm + 18.0)

    for zone in range(zones):
        origin_x = (zone * zone_width_px + zone_width_px // 2) - (coupon_width_px // 2)
        if origin_x < 0 or origin_x + coupon_width_px > LCD_WIDTH_PX:
            raise ValueError(f"Zone {zone + 1} coupon exceeds LCD bounds")
        draw_coupon(draw, origin_x, origin_y, zone + 1)

    return canvas


def main():
    parser = argparse.ArgumentParser(
        description="Generate a multi-zone LCD calibration-coupon PNG reference; does not produce .goo"
    )
    parser.add_argument("-o", "--output", default="native_pcb_cal_reference.png", help="Output PNG reference image (not a printer file)")
    parser.add_argument("-z", "--zones", type=int, choices=[4, 6, 8], default=6, help="Number of X-zones")
    parser.add_argument("--y-offset", type=float, default=6.0, help="Y distance from front edge (mm)")
    args = parser.parse_args()
    try:
        canvas = build_calibration_canvas(args.zones, args.y_offset)
    except ValueError as exc:
        parser.error(str(exc))
    output_png = Path(args.output).resolve()
    if output_png.suffix.lower() != ".png":
        parser.error("Reference output must use a .png extension; this script does not create .goo files")
    output_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_png, "PNG")
    print(f"Saved {args.zones}-zone calibration reference {output_png}. This PNG is not a printer file.")


if __name__ == "__main__":
    main()
