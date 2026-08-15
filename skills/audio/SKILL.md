---
name: audio
description: Extract, convert, trim, concatenate, normalize, fade, resample, and silence-detect audio using ffmpeg. Use when you need to modify audio tracks, change format or sample rate, edit timeline segments, or prepare audio for muxing back onto video.
license: MIT
compatibility: Requires ffmpeg and ffprobe on PATH. Scripts are Python 3.11+, run via `uv run` (no separate install step).
metadata:
  mediaskills-category: audio
  mediaskills-binaries: ffmpeg, ffprobe
---

# Audio

Audio processing with ffmpeg. Use this skill when you need to **change** audio — not just read metadata (use `inspect` for that).

## When to use

- **This skill** — extract audio from video, convert formats, trim/concat timeline edits, loudness normalize, fade, resample, find silence.
- **`inspect`** — read-only metadata before editing (duration, codecs, sample rate). Always probe first when unsure about input format.
- **`video-transformation`** — mux normalized or extracted audio back onto video (`replace_audio.py` and similar ops).
- **Raw ffmpeg** — fine for one-off filter chains, but these scripts return consistent JSON and auto-generate output paths.

## Gotchas

- **Trim with `-c copy`** — `trim.py` stream-copies for speed. Works for WAV and many containers; can fail or produce glitches on MP3/AAC with frame boundaries. Re-encode with ffmpeg manually if copy fails.
- **Concat requires matching codecs** — `concat.py` uses the concat demuxer with `-c copy`. All inputs must share codec, sample rate, and channel layout. Convert/resample first if needed.
- **Normalize outputs WAV** — `loudnorm` writes PCM WAV. Mux back to video with `video-transformation` `replace_audio.py`, or convert with `convert.py`.
- **Fade is fixed 1 s in** — `fade.py` applies `afade=t=in:st=0:d=1` only. Custom fade curves need raw ffmpeg.
- **Silence threshold is fixed** — `silence_detect.py` uses `noise=-30dB:d=0.5`. Pure tones (e.g. test fixtures) may report no silence; real speech/podcast material works best.
- **Extract vs video extract** — `extract.py` strips video (`-vn`) to WAV. For video-specific workflows, check `video-transformation` `extract_audio.py` too.

## Running scripts

This skill's scripts live in `scripts/` alongside this file. Before running any script, resolve its **absolute path** from *this skill's own directory* — do not assume the shell cwd is the skill folder, the repo root, or the workspace. Stay in the workspace (so media paths resolve) and pass the absolute script path to `uv run`:

```bash
uv run <skill_directory>/scripts/normalize.py --input "<path-to-media>"
```

`<skill_directory>` is a **placeholder**. Never pass those angle brackets to the shell — the command will fail. Replace it with a real absolute directory before invoking `uv run`.

How to get that directory (do this yourself; do not ask the user first; do not skip the skill):

1. If your tools showed a filesystem path when loading this `SKILL.md`, strip `SKILL.md` and use that folder.
2. If you already ran another mediaskills script (for example `.../audio/scripts/extract.py`), this skill is a **sibling** of that folder: same parent, directory name `audio`.
3. Otherwise search standard install locations and confirm the script exists:

```bash
NAME=audio
for d in \
  "$HOME/.agents/skills/$NAME" \
  "$HOME/.cursor/skills/$NAME" \
  "$HOME/.codex/skills/$NAME" \
  "$HOME/.claude/skills/$NAME" \
  "$PWD/.agents/skills/$NAME" \
  "$PWD/.cursor/skills/$NAME" \
  "$PWD/skills/$NAME"
do
  if [ -f "$d/SKILL.md" ] && [ -e "$d/scripts/normalize.py" ]; then
    SKILL_DIR=$(cd "$d" && pwd)
    break
  fi
done
[ -n "$SKILL_DIR" ] || { echo "mediaskills: $NAME not found" >&2; exit 1; }
uv run "$SKILL_DIR/scripts/normalize.py" --input "<path-to-media>"
```

Prefer absolute paths for `--input` / `--output` when cwd is uncertain.


## Missing binaries vs permissions

Before running any script, treat these two failures differently:

- If a required binary (`uv`, `ffmpeg`, `ffprobe`) reports `No such file or directory` or `command not found`: this is a missing or unreachable binary, **not** a permissions issue. Escalating sandbox permissions will not fix it. Run `command -v uv`, `command -v ffmpeg`, and `command -v ffprobe` to see whether they resolve at all. If not, install or re-link them (`install-media-tools` doctor/install) rather than retrying with wider permissions.
- Only escalate sandbox permissions if the error is explicitly a permission denial (e.g. `Operation not permitted`, `Permission denied`).

## Recipes

### Normalize then put audio back on video

1. Run `inspect` on the source to confirm duration and audio codec.
2. Normalize:

```bash
uv run <skill_directory>/scripts/normalize.py --input clip.mp4
```

3. Mux the normalized WAV onto the original video with `video-transformation` `replace_audio.py`.
4. Optional: specify bitrate/codec on replace for a smaller proxy encode.

### Extract clean audio only

```bash
uv run <skill_directory>/scripts/extract.py --input clip.mp4 --output dialogue.wav
```

Use `output_path` from JSON for downstream transcription or editing.

### Convert for 48 kHz AAC for delivery

```bash
uv run <skill_directory>/scripts/resample.py --input master.wav --sample-rate 48000 --output master_48k.wav
uv run <skill_directory>/scripts/convert.py --input master_48k.wav --format aac --output master.m4a
```

### Trim a segment and join clips

```bash
uv run <skill_directory>/scripts/trim.py --input intro.wav --start 0 --end 30 --output intro_trim.wav
uv run <skill_directory>/scripts/trim.py --input outro.wav --start 5 --end 60 --output outro_trim.wav
uv run <skill_directory>/scripts/concat.py --paths intro_trim.wav outro_trim.wav --output final.wav
```

### Find silence for auto-editing

```bash
uv run <skill_directory>/scripts/silence_detect.py --input podcast.wav
```

Read `data.silence_starts` / `data.silence_ends` (seconds) to split on pauses or detect dead air.

## Troubleshooting

| Error / symptom | Likely cause | Action |
| --- | --- | --- |
| `ffmpeg not found` | Binary missing | Run `install-media-tools` doctor/install |
| Concat fails / corrupt output | Mismatched codecs or sample rates | Resample/convert inputs to identical format first |
| Trim produces empty or tiny file | Start ≥ end or beyond duration | Check duration with `inspect`; verify `--start` / `--end` |
| `-c copy` trim fails | Codec doesn't support arbitrary cut points | Re-encode: `ffmpeg -ss START -to END -i IN -c:a pcm_s16le OUT.wav` |
| Normalize sounds wrong | Already heavily compressed source | Inspect peaks; consider manual `loudnorm` params via raw ffmpeg |
| No silence regions detected | Threshold too strict or continuous tone | Expected on sine test tones; try real speech audio |

## Available scripts

| Script | Purpose | Key flags |
| --- | --- | --- |
| `scripts/probe.py` | Full ffprobe JSON for an audio file | `--input` |
| `scripts/extract.py` | Strip video, write WAV | `--input`, `--output` |
| `scripts/convert.py` | Change format (mp3, aac, flac, …) | `--input`, `--format`, `--output` |
| `scripts/trim.py` | Cut a time range | `--input`, `--start`, `--end`, `--output` |
| `scripts/concat.py` | Join multiple files | `--paths`, `--output` |
| `scripts/normalize.py` | EBU-style loudness normalize | `--input`, `--output` |
| `scripts/fade.py` | 1-second fade-in | `--input`, `--output` |
| `scripts/resample.py` | Change sample rate | `--input`, `--sample-rate`, `--output` |
| `scripts/silence_detect.py` | List silence regions | `--input` |

Outputs default to the **workspace root** `.mediaskills/generated/` unless `--output` is set. Override with `$MEDIASKILLS_DATA_DIR/generated/` when set.

## Acceptance checks (agent must pass before delivery)

1. Contract: exit 0, `ok: true`, every `output_paths` entry exists and is non-empty.
2. Probe: `inspect.describe` on each audio output — duration, sample rate, and format match the request.
3. Spot-check: for trim/concat, duration ≈ sum of requested ranges; for normalize, listen/spot peaks are not clipped silence.
4. On failure: fix or escalate; do not present empty or truncated audio as complete.

## Do not use for

- Probing media metadata (use `inspect`)
- Video transforms (use `video-transformation`)
- Speech-to-text (use `speech-captions`)

## Related skills

- `install-media-tools` — install ffmpeg/ffprobe
- `inspect` — read-only metadata before processing
- `video-transformation` — mux/replace audio on video
