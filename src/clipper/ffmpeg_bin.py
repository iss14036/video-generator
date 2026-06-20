"""Resolve the ffmpeg binary to use, preferring a libass-enabled build."""

from __future__ import annotations

import shutil
from pathlib import Path

_FFMPEG_FULL = Path("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg")


def ffmpeg_path() -> str:
    if _FFMPEG_FULL.exists():
        return str(_FFMPEG_FULL)
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise FileNotFoundError("ffmpeg not found. Install it with `brew install ffmpeg-full`.")
