"""Transcribe a clip and burn animated, word-highlighted captions into the video."""

from __future__ import annotations

import subprocess
from pathlib import Path

from faster_whisper import WhisperModel

from clipper.ffmpeg_bin import ffmpeg_path
from clipper.reframe import TARGET_HEIGHT, TARGET_WIDTH

MAX_WORDS_PER_LINE = 4
MAX_GAP_SECONDS = 0.6
HIGHLIGHT_COLOR = "&H0000FFFF"  # ASS AABBGGRR -> opaque yellow
BASE_COLOR = "&H00FFFFFF"  # opaque white


def transcribe_to_words(src: Path, model_size: str = "base") -> list[dict]:
    model = WhisperModel(model_size, compute_type="auto")
    segments, _ = model.transcribe(str(src), vad_filter=True, word_timestamps=True)

    words = []
    for seg in segments:
        for w in seg.words:
            words.append({"text": w.word.strip(), "start": w.start, "end": w.end})
    return words


def _group_words(words: list[dict]) -> list[list[dict]]:
    lines: list[list[dict]] = []
    current: list[dict] = []
    for w in words:
        if current and (
            len(current) >= MAX_WORDS_PER_LINE
            or w["start"] - current[-1]["end"] > MAX_GAP_SECONDS
        ):
            lines.append(current)
            current = []
        current.append(w)
    if current:
        lines.append(current)
    return lines


def _format_ass_timestamp(seconds: float) -> str:
    centis = round(seconds * 100)
    hours, centis = divmod(centis, 360_000)
    minutes, centis = divmod(centis, 6_000)
    secs, centis = divmod(centis, 100)
    return f"{hours:01d}:{minutes:02d}:{secs:02d}.{centis:02d}"


_ASS_HEADER = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {TARGET_WIDTH}
PlayResY: {TARGET_HEIGHT}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,72,{BASE_COLOR},{HIGHLIGHT_COLOR},&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,0,2,60,60,200,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def words_to_ass(words: list[dict], ass_path: Path) -> Path:
    lines = _group_words(words)
    events = []
    for line in lines:
        texts = [w["text"] for w in line]
        for i, w in enumerate(line):
            styled = list(texts)
            styled[i] = f"{{\\c{HIGHLIGHT_COLOR}}}{styled[i]}{{\\c{BASE_COLOR}}}"
            text = " ".join(styled)
            start = _format_ass_timestamp(w["start"])
            end = _format_ass_timestamp(w["end"])
            events.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}")

    ass_path.write_text(_ASS_HEADER + "\n".join(events) + "\n", encoding="utf-8")
    return ass_path


def transcribe_to_ass(src: Path, ass_path: Path, model_size: str = "base") -> Path:
    words = transcribe_to_words(src, model_size)
    return words_to_ass(words, ass_path)


def burn_captions(src: Path, ass_path: Path, dst: Path) -> Path:
    cmd = [
        ffmpeg_path(), "-y",
        "-i", str(src),
        "-vf", f"ass={ass_path}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "copy",
        str(dst),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return dst
