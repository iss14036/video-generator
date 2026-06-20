"""clipper run <youtube_url> --clip START-END [--clip ...] [options]"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from clipper.captions import burn_captions, transcribe_to_ass
from clipper.download import download_clip
from clipper.reframe import center_crop_to_vertical


def _parse_timestamp(value: str) -> float:
    parts = value.split(":")
    if len(parts) == 1:
        return float(parts[0])
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    raise ValueError(f"Unrecognized timestamp format: {value}")


def _parse_clip_range(value: str) -> tuple[float, float]:
    try:
        start_str, end_str = value.split("-")
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"--clip must be START-END (e.g. 01:23-01:50), got: {value}"
        )
    start, end = _parse_timestamp(start_str), _parse_timestamp(end_str)
    if end <= start:
        raise argparse.ArgumentTypeError(f"clip end must be after start: {value}")
    return start, end


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="clipper")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Download, reframe, and caption clips from a YouTube video")
    run.add_argument("url", help="YouTube video URL")
    run.add_argument(
        "--clip", dest="clips", action="append", required=True, type=_parse_clip_range,
        metavar="START-END",
        help="Time range to clip, e.g. --clip 01:23-01:50 (repeatable)",
    )
    run.add_argument("--output-dir", type=Path, default=Path("output"))
    run.add_argument("--whisper-model", default="base",
                      help="faster-whisper model size: tiny, base, small, medium, large-v3")
    run.add_argument("--no-captions", action="store_true", help="Skip transcription/caption burn-in")
    return parser


def run_command(args: argparse.Namespace) -> None:
    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg not found on PATH. Install it (e.g. `brew install ffmpeg`) and retry.")

    args.output_dir.mkdir(parents=True, exist_ok=True)

    for i, (start, end) in enumerate(args.clips, start=1):
        name = f"clip_{i:02d}"
        print(f"[{name}] downloading {start:.1f}s-{end:.1f}s...")
        raw = download_clip(args.url, start, end, args.output_dir / "_raw", name)

        print(f"[{name}] reframing to 9:16...")
        vertical = center_crop_to_vertical(raw, args.output_dir / f"{name}_vertical.mp4")

        final = vertical
        if not args.no_captions:
            print(f"[{name}] transcribing...")
            ass_path = transcribe_to_ass(raw, args.output_dir / f"{name}.ass", args.whisper_model)
            print(f"[{name}] burning captions...")
            final = burn_captions(vertical, ass_path, args.output_dir / f"{name}_final.mp4")

        dest = args.output_dir / f"{name}.mp4"
        final.replace(dest)
        print(f"[{name}] done -> {dest}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "run":
        run_command(args)


if __name__ == "__main__":
    main()
