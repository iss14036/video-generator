"""Download a single time range from a YouTube video using yt-dlp.

Only the requested seconds are fetched (yt-dlp's download_ranges), so we
never pull the full video just to cut a short clip out of it.
"""

from __future__ import annotations

from pathlib import Path

import yt_dlp
from yt_dlp.utils import download_range_func


def download_clip(url: str, start: float, end: float, out_dir: Path, name: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(out_dir / f"{name}.%(ext)s")

    ydl_opts = {
        "format": "bv*[height<=1080]+ba/best",
        "outtmpl": outtmpl,
        "download_ranges": download_range_func(None, [(start, end)]),
        "force_keyframes_at_cuts": True,
        "merge_output_format": "mp4",
        "quiet": True,
        "noprogress": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    produced = out_dir / f"{name}.mp4"
    if not produced.exists():
        matches = list(out_dir.glob(f"{name}.*"))
        if not matches:
            raise FileNotFoundError(f"yt-dlp did not produce an output file for '{name}'")
        produced = matches[0]
    return produced
