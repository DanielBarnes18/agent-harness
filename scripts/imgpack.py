# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pillow>=11.0",
# ]
# ///
"""Pack, downscale and pixel-diff screenshots to cut vision token usage.

Usage:
    uv run scripts/imgpack.py img1.png img2.png --out sheet.jpg [--prev prev.jpg] [--diff-crop diff.jpg]
"""

from __future__ import annotations

import argparse
import math
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageStat

LABEL_BAR_HEIGHT = 24
PADDING = 8
CROP_MARGIN = 24


def is_blank_frame(img: Image.Image) -> bool:
    """Return True when an image is nearly a single solid color (e.g. crashed white/black render)."""
    stat = ImageStat.Stat(img.convert("RGB"))
    return max(stat.stddev) < 2.0


def build_contact_sheet(
    paths: list[pathlib.Path], max_width: int, cols: int | None = None
) -> tuple[Image.Image, list[str]]:
    """Combine images into one labeled, downscaled RGB contact sheet."""
    tiles: list[tuple[str, Image.Image]] = []
    warnings: list[str] = []
    for p in paths:
        with Image.open(p) as opened:
            rgb = opened.convert("RGB")
        if is_blank_frame(rgb):
            warnings.append(f"WARN: blank/solid frame detected: {p.name}")
        tiles.append((p.name, rgb))

    if len(tiles) == 1:
        _, single = tiles[0]
        if single.width > max_width:
            ratio = max_width / single.width
            single = single.resize((max_width, max(1, round(single.height * ratio))), Image.Resampling.LANCZOS)
        return single, warnings

    n = len(tiles)
    col_count = cols if cols and cols > 0 else (2 if n <= 4 else 3)
    row_count = math.ceil(n / col_count)

    cell_w = max(160, (max_width - PADDING * (col_count + 1)) // col_count)
    scaled: list[tuple[str, Image.Image]] = []
    max_h = 1
    for name, img in tiles:
        scale = min(1.0, cell_w / img.width)
        new_w = max(1, round(img.width * scale))
        new_h = max(1, round(img.height * scale))
        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS) if scale < 1.0 else img
        max_h = max(max_h, resized.height)
        scaled.append((name, resized))

    slot_h = max_h + LABEL_BAR_HEIGHT
    sheet_w = col_count * cell_w + PADDING * (col_count + 1)
    sheet_h = row_count * slot_h + PADDING * (row_count + 1)
    sheet = Image.new("RGB", (sheet_w, sheet_h), color=(24, 24, 28))
    draw = ImageDraw.Draw(sheet)

    for idx, (name, tile) in enumerate(scaled):
        r, c = divmod(idx, col_count)
        x = PADDING + c * (cell_w + PADDING)
        y = PADDING + r * (slot_h + PADDING)
        draw.rectangle([x, y, x + cell_w, y + LABEL_BAR_HEIGHT], fill=(38, 38, 44))
        draw.text((x + 6, y + 6), name[:48], fill=(235, 235, 240))
        sheet.paste(tile, (x, y + LABEL_BAR_HEIGHT))

    return sheet, warnings


def diff_images(
    current: Image.Image,
    previous: Image.Image,
    threshold: int = 4,
) -> tuple[float, tuple[int, int, int, int] | None, bool]:
    """Compare two RGB images; return (changed_pct, bbox, size_changed)."""
    size_changed = current.size != previous.size
    prev_rgb = previous.convert("RGB")
    if size_changed:
        prev_rgb = prev_rgb.resize(current.size, Image.Resampling.LANCZOS)
    curr_rgb = current.convert("RGB")

    diff = ImageChops.difference(curr_rgb, prev_rgb).convert("L")
    mask = diff.point(lambda px: 255 if px > threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        return 0.0, None, size_changed
    hist = mask.histogram()
    changed_pixels = hist[255] if len(hist) > 255 else 0
    total_pixels = max(1, curr_rgb.width * curr_rgb.height)
    return (100.0 * changed_pixels / total_pixels), bbox, size_changed


def save_diff_crop(img: Image.Image, bbox: tuple[int, int, int, int], out_path: pathlib.Path, quality: int) -> None:
    x0 = max(0, bbox[0] - CROP_MARGIN)
    y0 = max(0, bbox[1] - CROP_MARGIN)
    x1 = min(img.width, bbox[2] + CROP_MARGIN)
    y1 = min(img.height, bbox[3] + CROP_MARGIN)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.crop((x0, y0, x1, y1)).save(out_path, format="JPEG", quality=quality, optimize=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pack, downscale and pixel-diff screenshots.")
    parser.add_argument("images", nargs="+", type=pathlib.Path, help="Input image paths")
    parser.add_argument("--out", required=True, type=pathlib.Path, help="Output JPEG path")
    parser.add_argument("--prev", type=pathlib.Path, help="Previous image/sheet for pixel-diff gate")
    parser.add_argument("--diff-crop", type=pathlib.Path, help="Optional JPEG path for cropped diff region")
    parser.add_argument("--max-width", type=int, default=1280, help="Max output width in pixels (default: 1280)")
    parser.add_argument("--quality", type=int, default=82, help="JPEG quality (default: 82)")
    parser.add_argument("--cols", type=int, default=0, help="Grid columns for contact sheet (default: auto)")
    parser.add_argument("--threshold", type=int, default=4, help="Per-pixel diff threshold 0-255 (default: 4)")
    parser.add_argument("--force", action="store_true", help="Write --out even when diff is 0%%")
    args = parser.parse_args(argv)

    missing = [p for p in args.images if not p.is_file()]
    if missing:
        sys.stderr.write("Missing images: " + ", ".join(str(p) for p in missing) + "\n")
        return 2

    sheet, warnings = build_contact_sheet(args.images, max_width=args.max_width, cols=args.cols or None)
    for w in warnings:
        print(w)

    if args.prev and args.prev.is_file():
        with Image.open(args.prev) as prev_img:
            pct, bbox, size_changed = diff_images(sheet, prev_img, threshold=args.threshold)
        if pct == 0.0 and not size_changed:
            print(f"UNCHANGED (0.00% diff vs {args.prev.name}) - skip opening image")
            if not args.force:
                return 0
        else:
            dim_note = " [size changed]" if size_changed else ""
            print(f"CHANGED ({pct:.2f}% pixels, bbox={bbox}){dim_note}")
            if args.diff_crop and bbox is not None:
                save_diff_crop(sheet, bbox, args.diff_crop, quality=args.quality)
                print(f"Wrote diff crop: {args.diff_crop}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out, format="JPEG", quality=args.quality, optimize=True)
    kb = args.out.stat().st_size // 1024
    print(f"Wrote {args.out} ({sheet.width}x{sheet.height}, {kb} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
