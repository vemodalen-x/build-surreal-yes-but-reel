#!/usr/bin/env python3
"""Validate a 4K vertical YES/BUT Reel and its paired-image package."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")


def check(name: str, passed: bool, actual: object, expected: str) -> dict[str, object]:
    return {"name": name, "status": "pass" if passed else "fail", "actual": actual, "expected": expected}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--pairs-dir", type=Path)
    parser.add_argument("--expected-pairs", type=int)
    parser.add_argument("--max-image-mb", type=float, default=25.5)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        raise SystemExit("FFmpeg and FFprobe must be available on PATH")
    video = args.video.resolve()
    if not video.is_file():
        raise SystemExit(f"Video does not exist: {video}")

    probe = run(
        [
            ffprobe,
            "-v",
            "error",
            "-count_frames",
            "-show_entries",
            "format=duration,size,bit_rate",
            "-show_entries",
            "stream=index,codec_name,codec_type,width,height,r_frame_rate,pix_fmt,color_range,color_space,sample_rate,channels,nb_read_frames",
            "-of",
            "json",
            str(video),
        ]
    )
    if probe.returncode:
        raise SystemExit(probe.stderr.strip() or "FFprobe failed")
    media = json.loads(probe.stdout)
    streams = media.get("streams", [])
    video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), {})
    fps = float(Fraction(video_stream.get("r_frame_rate", "0/1")))
    duration = float(media.get("format", {}).get("duration", 0))
    checks = [
        check("canvas", video_stream.get("width") == 2160 and video_stream.get("height") == 3840, f"{video_stream.get('width')}x{video_stream.get('height')}", "2160x3840"),
        check("frame_rate", abs(fps - 30) < 0.01, fps, "30 fps"),
        check("video_codec", video_stream.get("codec_name") == "h264", video_stream.get("codec_name"), "h264"),
        check("pixel_format", video_stream.get("pix_fmt") == "yuv420p", video_stream.get("pix_fmt"), "yuv420p"),
        check("color_range", video_stream.get("color_range") == "tv", video_stream.get("color_range"), "tv/limited"),
        check("color_space", video_stream.get("color_space") == "bt709", video_stream.get("color_space"), "bt709"),
        check("duration", 5 <= duration <= 90, duration, "5-90 seconds"),
        check("audio_codec", audio_stream.get("codec_name") == "aac", audio_stream.get("codec_name"), "aac"),
        check("audio_sample_rate", audio_stream.get("sample_rate") == "48000", audio_stream.get("sample_rate"), "48000"),
        check("audio_channels", audio_stream.get("channels") == 2, audio_stream.get("channels"), "2"),
    ]

    black = run(
        [ffmpeg, "-hide_banner", "-loglevel", "info", "-i", str(video), "-vf", "blackdetect=d=0.12:pix_th=0.02", "-an", "-f", "null", "NUL" if sys.platform == "win32" else "/dev/null"]
    )
    black_segments = re.findall(r"black_start:[^\r\n]+", black.stderr)
    checks.append(check("black_frames", not black_segments, black_segments, "none >= 0.12 seconds"))

    pairs = []
    if args.pairs_dir:
        pair_dir = args.pairs_dir.resolve()
        pairs = [path for path in pair_dir.iterdir() if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}]
        if args.expected_pairs is not None:
            checks.append(check("pair_count", len(pairs) == args.expected_pairs, len(pairs), str(args.expected_pairs)))
        oversized = [path.name for path in pairs if path.stat().st_size > args.max_image_mb * 1024 * 1024]
        checks.append(check("pair_file_size", not oversized, oversized, f"each <= {args.max_image_mb} MB"))

    status = "pass" if all(item["status"] == "pass" for item in checks) else "fail"
    report = {
        "status": status,
        "video": str(video),
        "checks": checks,
        "probe": media,
        "pair_files": len(pairs),
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.json_out:
        target = args.json_out.resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
    return 0 if status == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
