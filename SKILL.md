---
name: build-surreal-yes-but-reel
description: Transform folders of travel or architecture photos into a coherent surreal editorial image series and a 4K YES/BUT social Reel. Use when Codex needs to analyze a photographer's recurring visual traits, generate background-preserving surreal variants with one recurring black figure seen from behind, build orientation-aware before/after pairs near a target file size, render Instagram Reels or Xiaohongshu video, create cover art and bilingual captions, or validate final media delivery.
---

# Build Surreal YES/BUT Reel

Create a non-destructive pipeline from original photographs to surreal edits, paired social images, a 4K vertical Reel, cover art, captions, and QA evidence.

## Required capabilities

- Use the built-in image generation/editing capability for surreal transformations and cover art.
- Use Python 3 with Pillow for deterministic pair composition.
- Use Node.js with pnpm or npm for the bundled Remotion template.
- Use FFmpeg and FFprobe for color normalization and delivery QA.

If image generation, Pillow, Node.js, or FFmpeg is unavailable, report the missing capability and continue only with the stages that remain verifiable.

## Output contract

Create a new output root. Never overwrite originals.

```text
output/
  surreal-edits/
  yes-but-pairs/
  reel-project/
  reel-master.mp4
  cover-art.png
  cover-final.png
  caption.md
  qa-report.json
```

Keep user photographs and generated media out of this skill's own directory and Git history.

## Workflow

### 1. Inventory and read the photographer's style

List supported images, inspect dimensions and orientation, and render a contact sheet when the set is larger than six images. View representative wide, vertical, bright, dark, architectural, and people-containing frames.

Write a short series bible separating:

- observed personal traits: framing, viewpoint, color, geometry, negative space, scale, and recurring subjects;
- project rules: palette, surreal device, texture, black-figure continuity, and edit boundaries.

Read [references/creative-direction.md](references/creative-direction.md) for the continuity rules.

### 2. Generate one surreal edit per source

View every local source before editing it. Generate each edit in a separate call so the prompt can follow the specific composition.

Preserve the source viewpoint, main architecture, perspective, crop, and recognizable landmarks. Reinterpret atmosphere, sky, surface, scale, or spatial logic. Add exactly one small matte-black figure seen from behind as the recurring guide.

Keep the figure visually consistent across the series:

- adult, anonymous silhouette;
- back facing camera;
- plain coat or simple clothing;
- roughly 1–4% of frame height unless scale requires less;
- placed on an existing leading line, threshold, stair, corridor, or open ground;
- no visible facial features and no additional people.

Read [references/image-prompts.md](references/image-prompts.md) before generating the series or cover.

Save lossless PNG edits first. Preserve the original basename plus `_surreal`.

### 3. Build YES/BUT pairs

Match originals and edits by camera filename or shared numeric identifier. Fail on missing or duplicate matches.

Use the orientation of the original photograph:

- landscape original: stack YES above BUT;
- portrait original: place YES left and BUT right.

Run:

```bash
python scripts/make_yes_but_pairs.py \
  --original-dir /path/to/originals \
  --surreal-dir /path/to/surreal-edits \
  --output-dir /path/to/yes-but-pairs \
  --target-mb 25
```

The script uses an ivory editorial matte, exact `YES,` and `BUT...` labels, thin black rules, high-quality 4:4:4 JPEG, and non-destructive output. Use `--format png` when lossless pairs matter more than upload size.

### 4. Create cover art

Generate a new 9:16 surreal image using one or two completed edits as style references. Request clean negative space and no embedded text. Add exact typography later through the Remotion cover composition.

The cover must contain the same architectural language, palette, and one black figure. Avoid a literal copy of any source composition.

### 5. Prepare the Reel project

Run:

```bash
python scripts/prepare_remotion_project.py \
  --pairs-dir /path/to/yes-but-pairs \
  --cover-art /path/to/cover-art.png \
  --output-project /path/to/reel-project \
  --location "Dib Bangkok" \
  --title "YES, BUT" \
  --outro "THE BUILDING STAYED. THE WORLD SHIFTED."
```

This copies the bundled template, stages only delivery inputs, and generates a typed manifest from real image dimensions.

Install and render:

```bash
cd /path/to/reel-project
pnpm install
pnpm exec remotion still src/index.ts SurrealYesButCover4K cover-final.png
pnpm exec remotion render src/index.ts SurrealYesBut4K reel-source.mp4 \
  --codec=h264 --crf=14 --pixel-format=yuv420p \
  --image-format=jpeg --jpeg-quality=100 --concurrency=2
```

Use 2160×3840, 30 fps, a first-frame hook, internal YES→BUT wipes, and a short surreal outro. Keep a silent 48 kHz stereo AAC bed when music will be selected from the platform library.

Read [references/delivery-spec.md](references/delivery-spec.md) before final encoding.

### 6. Normalize color and write captions

If FFprobe reports full-range `yuvj420p` or non-BT.709 metadata, convert once at CRF 14 with limited-range `yuv420p` and BT.709 tags. Do not repeatedly transcode.

Write a concise caption in the requested language. Describe the conceptual transformation, location, original authorship, and surreal reinterpretation without guaranteeing reach or virality. Read [references/publishing-and-attribution.md](references/publishing-and-attribution.md).

### 7. Validate the delivery

Run:

```bash
python scripts/qa_delivery.py \
  --video /path/to/reel-master.mp4 \
  --pairs-dir /path/to/yes-but-pairs \
  --expected-pairs 18 \
  --json-out /path/to/qa-report.json
```

Inspect a contact sheet from the final encoded file. Verify the intro, both layout types, mid-series frames, final pair, and outro. Treat technical success without visual inspection as incomplete.

## Safety and attribution

- Preserve originals and metadata-bearing source files.
- Do not publish or message external accounts without explicit authorization and authenticated tools.
- Declare original authorship only when the user owns all source photography and edit rights.
- Attribute conceptual inspirations; do not copy restrictive third-party prompts, code, documentation, or artwork.
- Never promise that hashtags, mentions, or a posting schedule will make content viral.
