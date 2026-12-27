# mediaskills

Open-source [Agent Skills](https://agentskills.io) for media processing — portable instructions and scripts that help AI agents work with video, audio, images, captions, and broadcast formats.

[![skills.sh](https://skills.sh/b/timelapsetech/mediaskills)](https://skills.sh/timelapsetech/mediaskills)
[![CI](https://github.com/timelapsetech/mediaskills/actions/workflows/ci.yml/badge.svg)](https://github.com/timelapsetech/mediaskills/actions/workflows/ci.yml)
[![Skills](https://img.shields.io/badge/skills-14-blue)](skills/index.json)
[![Tests](https://img.shields.io/badge/tests-213%2B-green)](./scripts/smoke.sh)
[![Spec](https://img.shields.io/badge/agentskills.io-compliant-purple)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Repository:** [timelapsetech/mediaskills](https://github.com/timelapsetech/mediaskills)  
**Home (site):** [mediaskills.ai](https://mediaskills.ai)  
**skills.sh:** [timelapsetech/mediaskills](https://skills.sh/timelapsetech/mediaskills)

## Quick start (agents)

Read [AGENTS.md](AGENTS.md) for skill routing. Machine-readable catalog: [skills/index.json](skills/index.json).

```bash
npx skills add timelapsetech/mediaskills --skill install-media-tools
npx skills add timelapsetech/mediaskills --skill inspect
bash <install-media-tools_skill_directory>/scripts/doctor.sh
```

Listed on [skills.sh](https://skills.sh/timelapsetech/mediaskills). Pin `@v0.1.7` when you need a reproducible install.

## Install

```bash
# List available skills
npx skills add timelapsetech/mediaskills --list

# Install all skills
npx skills add timelapsetech/mediaskills --all

# Install one skill
npx skills add timelapsetech/mediaskills --skill inspect

# Pin a release for reproducible environments
npx skills add timelapsetech/mediaskills@v0.1.7 --skill inspect

# Install globally
npx skills add timelapsetech/mediaskills -g --skill audio
```

## System dependencies

```bash
bash <install-media-tools_skill_directory>/scripts/doctor.sh
bash <install-media-tools_skill_directory>/scripts/install.sh          # plan only: prints commands
bash <install-media-tools_skill_directory>/scripts/install.sh --yes    # apply brew/apt after review
```

Python scripts use [uv](https://docs.astral.sh/uv/) (`uv run <skill_directory>/scripts/foo.py`) with PEP 723 inline dependencies. Replace `<skill_directory>` with a real absolute path (never pass that placeholder to the shell). If you already ran another mediaskills script, this skill is a sibling folder; otherwise search `$HOME/.agents/skills/<name>` or the path where `SKILL.md` was loaded.

| Skill | Extra requirements |
| --- | --- |
| `speech-captions` | faster-whisper (via `uv run`); models download on first use |
| `image`, `vision-analysis`, `forced-narrative-exact` | tesseract; ImageMagick `convert` (image/vision-analysis) |
| `download` | yt-dlp |
| `timecode` | PyPI `timecode` (auto via `uv run`) |

**Tested:** macOS, Ubuntu/Debian, Python 3.11–3.13, ffmpeg 6.x/7.x. See [CHANGELOG.md](CHANGELOG.md).

## Skills (14)

| Skill | Description |
| --- | --- |
| `install-media-tools` | Detect and install ffmpeg, ImageMagick, exiftool, tesseract, yt-dlp, uv |
| `inspect` | Probe, describe, compare, and batch-inspect media files |
| `audio` | Convert, trim, concat, normalize, fade, resample, silence-detect |
| `image` | Convert, resize, crop, rotate, flip, optimize, EXIF, OCR |
| `video-transformation` | Trim, concat, transcode, scale, proxy, extract, GIF, mux |
| `download` | Download media from URLs via yt-dlp |
| `timecode` | SMPTE timecode math (DF/NDF), conversion, and extraction |
| `speech-captions` | Whisper transcription, SRT/VTT export, language detection |
| `subtitles` | Convert, shift, extract, burn subtitles |
| `captions-compliance` | Caption rules, validation, SCC/SMPTE-TT export, busy zones |
| `shots` | Shot/cut detection and midpoint frame extraction |
| `program-master` | Fade-aware black+silence segmentation, labeled manifests, thumbnail PDF reports |
| `forced-narrative-exact` | Exhaustive frame-accurate burned-in dialogue inventory and completeness QC |
| `vision-analysis` | Frame extraction, agent-guided analysis, on-screen text reports |

Each `SKILL.md` includes when-to-use, gotchas, recipes, and **do not use for** boundaries.

## Documentation

| Doc | Audience |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Agent skill routing |
| [docs/SCRIPT_CONTRACT.md](docs/SCRIPT_CONTRACT.md) | JSON stdout contract |
| [docs/ERRORS.md](docs/ERRORS.md) | Common failures |
| [docs/workflows/](docs/workflows/) | End-to-end cookbooks |
| [docs/COMPARISON.md](docs/COMPARISON.md) | vs raw ffmpeg / MCP |
| [docs/FIXTURES.md](docs/FIXTURES.md) | Golden test media |
| [SUPPORT.md](SUPPORT.md) | Supported platforms |
| [SECURITY.md](SECURITY.md) | Vulnerability reporting |
| [CHANGELOG.md](CHANGELOG.md) | Release notes |

## Script contract

```json
{"ok": true, "op": "inspect.probe", "data": {...}, "output_paths": ["/path/to/output"]}
```

Exit codes: `0` ok · `1` bad args · `2` missing binary · `3` processing failure.

Full spec: [docs/SCRIPT_CONTRACT.md](docs/SCRIPT_CONTRACT.md).

## Development

GitHub Actions runs `./scripts/smoke.sh --full --self-test` on push and pull requests. The same gate still runs locally (and on `git push` via the pre-push hook). Actions also deploys the [doc site](site/).

```bash
./scripts/bootstrap.sh             # uv sync + installs pre-push smoke hook
./scripts/smoke.sh                 # before every push
./scripts/smoke.sh --full --self-test  # pre-publish / release confidence
```

| Command | Purpose |
| --- | --- |
| `./scripts/check.sh` | Fast: validate, index check, pytest |
| `./scripts/smoke.sh` | Doctor + check.sh (also runs on `git push` via hooks) |
| `./scripts/smoke.sh --full --self-test` | CLI help smoke + golden skill self-tests |
| `./scripts/smoke.sh --whisper` | Opt-in Whisper ASR integration tests |
| `./scripts/install-git-hooks.sh` | Re-install pre-push hook if needed |
| `python scripts/list_ops.py --write` | Refresh `skills/index.json` |

See [CONTRIBUTING.md](CONTRIBUTING.md). Agents: verify outputs before delivery — [AGENTS.md](AGENTS.md).

## License

MIT — see [LICENSE](LICENSE). [Code of Conduct](CODE_OF_CONDUCT.md).
