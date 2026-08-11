#!/usr/bin/env python3
"""Compose non-destructive YES/BUT pairs from originals and surreal edits."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError as exc:  # pragma: no cover - dependency error path
    raise SystemExit("Pillow is required: python -m pip install pillow") from exc


SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}
CAMERA_ID = re.compile(r"(?i)(?:DSC|IMG|PXL|DJI|_MG)[-_]?\d+")
NUMBER = re.compile(r"\d+")
SUFFIX = re.compile(
    r"(?i)(?:[_-](?:surreal|edited|edit|abstract|but|yes|original|orig|final|v\d+))+$"
)
LEADING_INDEX = re.compile(r"^\d{1,4}[_-]+")


def natural_key(value: str) -> list[object]:
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", value)]


def image_key(path: Path) -> str:
    stem = path.stem
    match = CAMERA_ID.search(stem)
    if match:
        return match.group(0).replace("-", "").replace("_", "").upper()
    cleaned = LEADING_INDEX.sub("", stem)
    cleaned = SUFFIX.sub("", cleaned)
    digits = NUMBER.findall(cleaned)
    return digits[-1] if digits else cleaned.casefold()


def collect(folder: Path) -> dict[str, Path]:
    if not folder.is_dir():
        raise ValueError(f"Image directory does not exist: {folder}")
    result: dict[str, Path] = {}
    for path in sorted(folder.iterdir(), key=lambda item: natural_key(item.name)):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED:
            continue
        key = image_key(path)
        if key in result:
            raise ValueError(f"Duplicate match key {key!r}: {result[key].name}, {path.name}")
        result[key] = path
    if not result:
        raise ValueError(f"No supported images found in {folder}")
    return result


def load_rgb(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def find_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates: list[Path] = []
    windows = os.environ.get("WINDIR")
    if windows:
        candidates.extend(
            [Path(windows) / "Fonts" / "arialbd.ttf", Path(windows) / "Fonts" / "Arial.ttf"]
        )
    candidates.extend(
        [
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/Library/Fonts/Arial Bold.ttf"),
        ]
    )
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def contained(image: Image.Image, size: tuple[int, int], matte: tuple[int, int, int]) -> Image.Image:
    fitted = ImageOps.contain(image, size, method=Image.Resampling.LANCZOS)
    panel = Image.new("RGB", size, matte)
    panel.paste(fitted, ((size[0] - fitted.width) // 2, (size[1] - fitted.height) // 2))
    return panel


def draw_label(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    strip_height: int,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    text_height = box[3] - box[1]
    y = xy[1] + max(0, (strip_height - text_height) // 2 - box[1])
    draw.text((xy[0], y), text, fill=(15, 15, 15), font=font)


def compose(
    original: Image.Image,
    surreal: Image.Image,
    matte_hex: str,
) -> tuple[Image.Image, str]:
    matte = tuple(int(matte_hex[index : index + 2], 16) for index in (1, 3, 5))
    landscape = original.width >= original.height
    panel_width, panel_height = original.size
    margin = max(48, round(min(panel_width, panel_height) * 0.025))
    gap = max(32, round(min(panel_width, panel_height) * 0.018))
    label_height = max(100, round(min(panel_width, panel_height) * 0.07))
    font = find_font(max(64, round(label_height * 0.58)))
    yes = contained(original, (panel_width, panel_height), matte)
    but = contained(surreal, (panel_width, panel_height), matte)

    if landscape:
        layout = "top-bottom"
        canvas = Image.new(
            "RGB",
            (
                panel_width + 2 * margin,
                2 * panel_height + 2 * label_height + gap + 2 * margin,
            ),
            matte,
        )
        draw = ImageDraw.Draw(canvas)
        first_y = margin + label_height
        second_label_y = first_y + panel_height + gap
        second_y = second_label_y + label_height
        draw_label(draw, "YES,", (margin, margin), label_height, font)
        draw_label(draw, "BUT...", (margin, second_label_y), label_height, font)
        canvas.paste(yes, (margin, first_y))
        canvas.paste(but, (margin, second_y))
        border = max(2, round(panel_width * 0.0012))
        draw.rectangle((margin, first_y, margin + panel_width - 1, first_y + panel_height - 1), outline=(15, 15, 15), width=border)
        draw.rectangle((margin, second_y, margin + panel_width - 1, second_y + panel_height - 1), outline=(15, 15, 15), width=border)
        return canvas, layout

    layout = "left-right"
    canvas = Image.new(
        "RGB",
        (2 * panel_width + gap + 2 * margin, panel_height + label_height + 2 * margin),
        matte,
    )
    draw = ImageDraw.Draw(canvas)
    right_x = margin + panel_width + gap
    panel_y = margin + label_height
    draw_label(draw, "YES,", (margin, margin), label_height, font)
    draw_label(draw, "BUT...", (right_x, margin), label_height, font)
    canvas.paste(yes, (margin, panel_y))
    canvas.paste(but, (right_x, panel_y))
    border = max(2, round(panel_width * 0.0012))
    draw.rectangle((margin, panel_y, margin + panel_width - 1, panel_y + panel_height - 1), outline=(15, 15, 15), width=border)
    draw.rectangle((right_x, panel_y, right_x + panel_width - 1, panel_y + panel_height - 1), outline=(15, 15, 15), width=border)
    return canvas, layout


def jpeg_bytes(image: Image.Image, quality: int) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=quality, subsampling=0, optimize=False)
    return buffer.getvalue()


def save_target_jpeg(image: Image.Image, output: Path, target_mb: float) -> tuple[int, int]:
    target = int(target_mb * 1024 * 1024)
    best: tuple[int, bytes] | None = None
    low, high = 50, 100
    while low <= high:
        quality = (low + high) // 2
        encoded = jpeg_bytes(image, quality)
        if len(encoded) <= target:
            best = (quality, encoded)
            low = quality + 1
        else:
            high = quality - 1
    if best is None:
        quality = 50
        encoded = jpeg_bytes(image, quality)
        if len(encoded) > target:
            raise ValueError(
                f"Cannot fit {output.name} below {target_mb:.2f} MB even at JPEG quality 50"
            )
        best = (quality, encoded)
    output.write_bytes(best[1])
    return best[0], len(best[1])


def matched_keys(originals: dict[str, Path], surreal: dict[str, Path]) -> Iterable[str]:
    missing_edits = sorted(set(originals) - set(surreal), key=natural_key)
    missing_originals = sorted(set(surreal) - set(originals), key=natural_key)
    if missing_edits or missing_originals:
        parts = []
        if missing_edits:
            parts.append(f"missing surreal edits: {', '.join(missing_edits)}")
        if missing_originals:
            parts.append(f"missing originals: {', '.join(missing_originals)}")
        raise ValueError("; ".join(parts))
    return sorted(originals, key=natural_key)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-dir", required=True, type=Path)
    parser.add_argument("--surreal-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--target-mb", type=float, default=25.0)
    parser.add_argument("--format", choices=("jpeg", "png"), default="jpeg")
    parser.add_argument("--matte", default="#F3F0E8")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if not re.fullmatch(r"#[0-9a-fA-F]{6}", args.matte):
        parser.error("--matte must be a six-digit hex color such as #F3F0E8")
    if args.target_mb <= 0:
        parser.error("--target-mb must be positive")

    originals = collect(args.original_dir.resolve())
    surreal = collect(args.surreal_dir.resolve())
    keys = list(matched_keys(originals, surreal))
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []

    for index, key in enumerate(keys, start=1):
        original_path = originals[key]
        surreal_path = surreal[key]
        original = load_rgb(original_path)
        edited = load_rgb(surreal_path)
        pair, layout = compose(original, edited, args.matte)
        suffix = ".png" if args.format == "png" else ".jpg"
        size_tag = "lossless" if args.format == "png" else f"{args.target_mb:g}MB"
        output = output_dir / f"{index:02d}_{key}_YES-BUT_{layout}_{size_tag}{suffix}"
        if output.exists() and not args.overwrite:
            raise FileExistsError(f"Output exists; use --overwrite to replace it: {output}")
        if args.format == "png":
            pair.save(output, "PNG", compress_level=6)
            quality = None
            size_bytes = output.stat().st_size
        else:
            quality, size_bytes = save_target_jpeg(pair, output, args.target_mb)
        records.append(
            {
                "index": index,
                "key": key,
                "original": str(original_path),
                "surreal": str(surreal_path),
                "output": output.name,
                "layout": layout,
                "width": pair.width,
                "height": pair.height,
                "bytes": size_bytes,
                "jpeg_quality": quality,
            }
        )
        print(f"[{index}/{len(keys)}] {output.name} ({size_bytes / 1024 / 1024:.2f} MB)")

    manifest = output_dir / "yes-but-manifest.json"
    manifest.write_text(json.dumps({"pairs": records}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifest: {manifest}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
