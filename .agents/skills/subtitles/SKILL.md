---
name: subtitles
description: Convert, shift, extract, and burn subtitle files (SRT/WebVTT). Use when you already have caption text or embedded subtitle tracks and need format conversion, sync adjustment, extraction from containers, or hardcoded captions on video.
license: MIT
compatibility: Requires ffmpeg and ffprobe on PATH. `burn.py` also needs Pillow (installed via `uv run`). Scripts are Python 3.11+.
metadata:
  mediaskills-category: captions
  mediaskills-binaries: ffmpeg, ffprobe
---

# Subtitles

Subtitle file operations and burn-in. Use this skill when you need to **work with caption files or embedded tracks** — not automatic speech recognition (use `speech-captions` for that).

## When to use

- **This skill** — SRT ↔ VTT conversion, sync offset, extract `0:s:0` subtitle stream, burn SRT into video.
- **`speech-captions`** — generate captions from spoken audio when no subtitle track exists.
- **`video-transformation`** — mux soft subtitles into a container, transcode, or re-wrap streams without burning.
- **`inspect`** — list streams and confirm a subtitle track exists before `extract.py`.

## Gotchas

- **Extract maps first subtitle stream only** — `extract.py` uses `-map 0:s:0`. Multi-language containers may need manual ffmpeg maps for other indices.
- **Burn re-encodes video** — `burn.py` overlays PNG captions and outputs H.264 (`libx264`, CRF 20). Audio is stream-copied when present. Expect generation time to scale with cue count.
- **Burn expects SRT** — WebVTT must be converted with `convert.py` first. VTT timing and styling tags are not preserved on burn.
- **Shift clamps to zero** — negative offsets clamp cue starts at `0.0`; very negative shifts can collapse short cues to a 0.1 s minimum duration.
- **No libass dependency** — burn uses Pillow text rendering with a simple bottom-centered box. Complex ASS styling (fonts, positioning, karaoke) is not supported.
- **SRT vs VTT on shift** — output format follows input extension (`.srt` or `.vtt`). Convert first if you need a different target format.

## Running scripts

This skill's scripts live in `scripts/` alongside this file. Before running any script, resolve its **absolute path** from *this skill's own directory* — do not assume the shell cwd is the skill folder, the repo root, or the workspace. Stay in the workspace (so media paths resolve) and pass the absolute script path to `uv run`:

```bash
uv run <skill_directory>/scripts/convert.py --input captions.srt --format vtt
```

`<skill_directory>` is a **placeholder**. Never pass those angle brackets to the shell — the command will fail. Replace it with a real absolute directory before invoking `uv run`.

How to get that directory (do this yourself; do not ask the user first; do not skip the skill):

1. If your tools showed a filesystem path when loading this `SKILL.md`, strip `SKILL.md` and use that folder.
2. If you already ran another mediaskills script (for example `.../audio/scripts/extract.py`), this skill is a **sibling** of that folder: same parent, directory name `subtitles`.
3. Otherwise search standard install locations and confirm the script exists:

```bash
NAME=subtitles
for d in \
  "$HOME/.agents/skills/$NAME" \
  "$HOME/.cursor/skills/$NAME" \
  "$HOME/.codex/skills/$NAME" \
  "$HOME/.claude/skills/$NAME" \
  "$PWD/.agents/skills/$NAME" \
  "$PWD/.cursor/skills/$NAME" \
  "$PWD/skills/$NAME"
do
  if [ -f "$d/SKILL.md" ] && [ -e "$d/scripts/convert.py" ]; then
    SKILL_DIR=$(cd "$d" && pwd)
    break
  fi
done
[ -n "$SKILL_DIR" ] || { echo "mediaskills: $NAME not found" >&2; exit 1; }
uv run "$SKILL_DIR/scripts/convert.py" --input captions.srt --format vtt
```

Prefer absolute paths for `--input` / `--output` when cwd is uncertain.


## Missing binaries vs permissions

Before running any script, treat these two failures differently:

- If a required binary (`uv`, `ffmpeg`, `ffprobe`) reports `No such file or directory` or `command not found`: this is a missing or unreachable binary, **not** a permissions issue. Escalating sandbox permissions will not fix it. Run `command -v uv`, `command -v ffmpeg`, and `command -v ffprobe` to see whether they resolve at all. If not, install or re-link them (`install-media-tools` doctor/install) rather than retrying with wider permissions.
- Only escalate sandbox permissions if the error is explicitly a permission denial (e.g. `Operation not permitted`, `Permission denied`).

## Recipes

### Convert SRT to WebVTT for HTML5 players

```bash
uv run <skill_directory>/scripts/convert.py --input captions.srt --format vtt --output captions.vtt
```

### Fix captions that start 1.5 seconds early

```bash
uv run <skill_directory>/scripts/shift.py --input captions.srt --offset-seconds 1.5
```

Use negative values if captions are late relative to dialogue.

### Extract embedded subtitles from MKV/MP4

```bash
uv run <skill_directory>/scripts/extract.py --input movie.mkv --output extracted.srt
```

Fails clearly when no subtitle stream exists — fall back to `speech-captions transcribe`.

### Hardcode captions for social delivery

```bash
uv run <skill_directory>/scripts/burn.py --input clip.mp4 --subtitle captions.srt --output clip_subbed.mp4
```

Each cue becomes a timed full-frame PNG overlay; plan for longer encodes on caption-heavy videos.

### Typical workflow after ASR

1. `speech-captions transcribe` → SRT
2. `subtitles shift` — fix sync
3. `subtitles convert` — VTT for web, keep SRT for editors
4. `subtitles burn` — optional deliverable without player subtitle support

## Troubleshooting

| Error / symptom | Likely cause | Action |
| --- | --- | --- |
| `No embedded subtitle track found` | Container has no `s:` stream | Use `speech-captions transcribe` or mux subs first |
| `No subtitle cues found` | Empty or malformed file | Validate SRT/VTT structure; re-export from editor |
| `ffmpeg failed` on burn | Overlay filter error, corrupt video | Probe with `inspect`; test shorter clip |
| Wrong language track extracted | Not stream `0:s:0` | Extract manually with ffmpeg `-map 0:s:N` |
| Blurry burned text | Small output resolution | Use higher-res source; burn scales font to frame height |

## Available scripts

| Script | Purpose |
| --- | --- |
| `scripts/convert.py` | SRT ↔ WebVTT |
| `scripts/shift.py` | Offset all cue timings |
| `scripts/extract.py` | Pull embedded subtitle track to SRT |
| `scripts/burn.py` | Hardcode SRT captions into video |

## Acceptance checks (agent must pass before delivery)

1. Contract: exit 0, `ok: true`, every `output_paths` entry exists and is non-empty.
2. Spot-check: after `shift.py`, first/last cue times moved by the requested offset; after `burn.py`, re-`inspect` and visually sample burned frames.
3. On failure: fix timing/path and retry; do not deliver burn-in without opening at least one frame.

## Do not use for

- Automatic speech recognition (use `speech-captions`)
- FCC/SCC compliance validation (use `captions-compliance`)
- On-screen text / graphics QC (use `vision-analysis`)

## Related skills

- `speech-captions` — automatic transcription to SRT/VTT
- `video-transformation` — trim, transcode, mux without burning
- `inspect` — stream and duration metadata
- `install-media-tools` — install ffmpeg/ffprobe
