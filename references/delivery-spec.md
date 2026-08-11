# Delivery specification

## Image pairs

- Layout follows original orientation: landscape → top/bottom; portrait → left/right.
- Matte: warm ivory, default `#F3F0E8`.
- Labels: exact `YES,` and `BUT...` in bold black sans serif.
- Preserve aspect ratio; do not stretch panels.
- Default JPEG: 4:4:4 chroma, highest quality that stays at or below 25 MB.
- Keep lossless PNG intermediates when future editing is expected.

## Reel master

- Canvas: 2160×3840, 9:16.
- Frame rate: 30 fps constant.
- Duration: normally 20–45 seconds; remain below platform limits.
- Video: H.264 High Profile, CRF 14 master, `yuv420p`, limited range.
- Color: BT.709 matrix, primaries, and transfer metadata.
- Audio: AAC LC, 48 kHz stereo; a silent bed is acceptable for in-platform music.
- Fast start: move the MP4 `moov` atom to the beginning.
- No black first frame; the first frame must communicate the hook.

## Color normalization

Use only when the source master is tagged full-range JPEG or non-BT.709:

```bash
ffmpeg -i reel-source.mp4 \
  -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -preset slow -crf 14 -threads 4 \
  -profile:v high -level:v 5.2 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a copy -movflags +faststart reel-master.mp4
```

Limit x264 threads on high-resolution vertical video to avoid memory spikes.

## Visual QA

Extract at least eight evenly spaced frames from the final file. Check typography, crop, reveal timing, figure visibility, color continuity, and the outro. Run black-frame detection with a minimum duration near 0.12 seconds.
