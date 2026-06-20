"""Reframe a clip to TikTok's 9:16 vertical aspect ratio via center crop."""

from __future__ import annotations

import subprocess
from pathlib import Path

from clipper.ffmpeg_bin import ffmpeg_path

TARGET_WIDTH = 1080
TARGET_HEIGHT = 1920


def center_crop_to_vertical(src: Path, dst: Path) -> Path:
    # Scale so the frame fully covers the target box, then crop the center.
    crop_filter = (
        f"scale={TARGET_WIDTH}:{TARGET_HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={TARGET_WIDTH}:{TARGET_HEIGHT}"
    )
    cmd = [
        ffmpeg_path(), "-y",
        "-i", str(src),
        "-vf", crop_filter,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        str(dst),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return dst
