# yt-clipper

Clip YouTube videos into vertical, captioned, TikTok-ready MP4s.

Downloads only the requested time ranges (via `yt-dlp`), center-crops to 9:16,
transcribes the audio (`faster-whisper`), and burns in captions (`ffmpeg`).

## Requirements

- Python 3.10+
- `ffmpeg-full` (the default Homebrew `ffmpeg` formula lacks `libass`, which is
  needed for the `subtitles` filter used to burn in captions):

  ```bash
  brew install ffmpeg-full
  ```

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
clipper run "https://www.youtube.com/watch?v=VIDEO_ID" \
  --clip 01:23-01:50 \
  --clip 05:00-05:30 \
  --output-dir output/
```

- `--clip START-END` — time range to clip (`SS`, `MM:SS`, or `HH:MM:SS`); repeatable.
- `--output-dir` — where final clips are written (default: `output/`).
- `--whisper-model` — `tiny`, `base` (default), `small`, `medium`, or `large-v3`.
- `--no-captions` — skip transcription and caption burn-in.

Each clip is written to `output/clip_NN.mp4`, vertical (1080x1920) and ready
to upload to TikTok manually.
