# Workflow: Broadcast captions package

Speech to SRT, compliance pass, export SCC/SMPTE-TT.

## Steps

```bash
# 1. Transcribe (or use existing SRT)
uv run <speech-captions_skill_directory>/scripts/transcribe.py --input clip.mp4 --model small --output captions.srt

# 2. Validate and format
uv run <captions-compliance_skill_directory>/scripts/validate.py --input captions.srt
uv run <captions-compliance_skill_directory>/scripts/format.py --input captions.srt --output captions_fmt.srt

# 3. Export broadcast formats
uv run <captions-compliance_skill_directory>/scripts/to-scc.py --input captions_fmt.srt --output captions.scc
uv run <captions-compliance_skill_directory>/scripts/to-smpte-tt.py --input captions_fmt.srt --output captions.xml
```

## One-shot pipeline

```bash
uv run <captions-compliance_skill_directory>/scripts/to-captions-pipeline.py --input clip.mp4 --model tiny
```

## Agent notes

- Align 29.97 DF sequences with `timecode` skill before frame-critical exports.
- `validate.py` returns issues — fix with `format.py` before SCC export.
- Compliance scripts are heuristics, not legal certification.

## Related skills

`speech-captions` → `captions-compliance` → (`subtitles` for burn-in if needed)
