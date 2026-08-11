#!/usr/bin/env python3
"""Stage YES/BUT pairs and cover art into the bundled Remotion template."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required: python -m pip install pillow") from exc


SUPPORTED = {".jpg", ".jpeg", ".png", ".webp"}


def infer_layout(path: Path, width: int, height: int) -> str:
    name = path.name.lower()
    if "top-bottom" in name:
        return "top-bottom"
    if "left-right" in name:
        return "left-right"
    return "left-right" if width > height else "top-bottom"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs-dir", required=True, type=Path)
    parser.add_argument("--cover-art", required=True, type=Path)
    parser.add_argument("--output-project", required=True, type=Path)
    parser.add_argument("--location", required=True)
    parser.add_argument("--title", default="YES, BUT")
    parser.add_argument("--subtitle", default="A SURREAL WALK")
    parser.add_argument("--outro", default="THE BUILDING STAYED. THE WORLD SHIFTED.")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parents[1]
    template = skill_root / "assets" / "remotion-template"
    pairs_dir = args.pairs_dir.resolve()
    cover_art = args.cover_art.resolve()
    output = args.output_project.resolve()
    if not template.is_dir():
        raise ValueError(f"Bundled Remotion template is missing: {template}")
    if not pairs_dir.is_dir():
        raise ValueError(f"Pairs directory does not exist: {pairs_dir}")
    if not cover_art.is_file():
        raise ValueError(f"Cover art does not exist: {cover_art}")
    if output.exists():
        raise FileExistsError(f"Output project already exists: {output}")

    images = sorted(
        [path for path in pairs_dir.iterdir() if path.is_file() and path.suffix.lower() in SUPPORTED],
        key=lambda path: path.name.lower(),
    )
    if not images:
        raise ValueError(f"No paired images found in {pairs_dir}")

    shutil.copytree(template, output)
    public = output / "public"
    photo_dir = public / "photos"
    photo_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(cover_art, public / "cover-art.png")
    manifest = []
    for path in images:
        target = photo_dir / path.name
        shutil.copy2(path, target)
        with Image.open(path) as image:
            width, height = image.size
        manifest.append(
            {
                "file": path.name,
                "width": width,
                "height": height,
                "layout": infer_layout(path, width, height),
            }
        )

    generated = (
        "export type Layout = 'top-bottom' | 'left-right';\n\n"
        "export type Photo = {file: string; width: number; height: number; layout: Layout};\n\n"
        f"export const project = {json.dumps({'location': args.location, 'title': args.title, 'subtitle': args.subtitle, 'outro': args.outro}, ensure_ascii=False, indent=2)} as const;\n\n"
        f"export const photos: Photo[] = {json.dumps(manifest, ensure_ascii=False, indent=2)};\n"
    )
    (output / "src" / "generated-manifest.ts").write_text(generated, encoding="utf-8")
    print(f"Created Remotion project: {output}")
    print(f"Staged pairs: {len(manifest)}")
    print("Next: install dependencies, render SurrealYesBut4K and SurrealYesButCover4K")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
