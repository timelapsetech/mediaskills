# Workflow: 29.97 drop-frame edit from timecode

Convert timecode to seconds for ffmpeg trim points.

## Steps

```bash
# 1. Detect format if unknown
uv run <timecode_skill_directory>/scripts/detect_format.py --timecode 01:00:00;00 --fps 29.97

# 2. Convert in/out points to seconds (wall-clock for ffmpeg -ss)
uv run <timecode_skill_directory>/scripts/to_seconds.py --timecode 00:10:00;00 --fps 29.97
uv run <timecode_skill_directory>/scripts/to_seconds.py --timecode 00:12:30;00 --fps 29.97

# 3. Trim using seconds_realtime from JSON
uv run <video-transformation_skill_directory>/scripts/trim.py --input clip.mov --start <in_seconds> --end <out_seconds>
```

## Cross-fps sequence

```bash
uv run <timecode_skill_directory>/scripts/convert.py \
  --timecode 00:10:00:00 \
  --from-fps 24 \
  --to-fps 29.97
```

## DF ↔ NDF

```bash
uv run <timecode_skill_directory>/scripts/convert_df.py \
  --timecode 01:00:00;00 \
  --fps 29.97 \
  --to non-drop-frame
```

## Embedded SMPTE on broadcast masters

Many `.mov` masters start at e.g. `00:58:40;00` with episode at `01:00:00;00`:

```bash
uv run <timecode_skill_directory>/scripts/extract.py --input master.mov
uv run <timecode_skill_directory>/scripts/calculate.py --timecode 00:58:40;00 --op add --offset-seconds 80.013 --fps 30000/1001
```

For labeled segment tables with embedded TC, use **program-master** `label_segments.py` + `compile.py`.

## Agent notes

- Semicolon (`;`) in frame field = drop-frame display.
- Prefer `seconds_realtime` for ffmpeg on NTSC DF material.
- See `skills/timecode/references/DF_NDF.md` for background.

## Verification gate

```bash
# 4. Confirm trim duration ≈ (end − start) from to_seconds
uv run <inspect_skill_directory>/scripts/describe.py --input <trimmed_output>
```

Assert `data.duration` ≈ (`out_seconds` − `in_seconds`) within ~0.15s (container rounding). Re-run trim if not.

## Related skills

`timecode` → `video-transformation` → `inspect`
