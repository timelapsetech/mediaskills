# Changelog

All notable changes to this project are documented here.

Format based on [Keep a Changelog](https://keepachangelog.com/). Versioning follows [Semantic Versioning](https://semver.org/).

## [0.1.7] - 2026-12-27

### Added

- Per-script `uv lock --script` SHA-256 lockfiles (`<script>.py.lock`) for every skill script with PEP 723 dependencies
- Repo-wide security regression tests (`tests/test_security.py`) and Ruff Bandit (`S`) linting in `scripts/check.sh`
- Skill-mirror sync/check (`scripts/sync_skill_mirrors.py`) so `.agents/skills/` and `agent/skills/` cannot drift from `skills/`

### Changed

- Exact-pinned all PEP 723 skill dependencies (`timecode==1.5.1`, `pillow==13.0.0`, `pytesseract==0.3.13`, `numpy==2.4.6`, `opencv-python-headless==4.14.0.94`, `faster-whisper==1.2.1`); upgraded `pypdf` to `7.4.2` and `reportlab` to `5.2.0`
- Hardened `download/url.py` (http/https only, `--no-exec --no-playlist --`), ImageMagick/ExifTool/OCR wrappers, Whisper `--model` allowlist (`--allow-custom-model` opt-in), and `scan_caption_band.py` `--frames-dir` deletion guard
- `scripts/bootstrap.sh` no longer pipes the uv installer into a shell; `install-media-tools` pins the Linux `uv` pip fallback to `uv==0.14.0`
- Site dependencies upgraded (`astro@7.5.3`) and GitHub Actions pinned to commit SHAs
- README and site install commands keep unpinned `npx skills add timelapsetech/mediaskills`; `@v0.1.7` is the pin for reproducible installs

## [0.1.6] - 2026-12-27

### Added

- `skills.sh.json` groupings for the [skills.sh](https://skills.sh/timelapsetech/mediaskills) repository page
- GitHub Actions CI workflow that runs `./scripts/smoke.sh --full --self-test`
- Dependabot updates for GitHub Actions, npm (`site/`), and uv

### Changed

- README and site install commands default to unpinned `npx skills add timelapsetech/mediaskills`; `@v0.1.6` is the pin for reproducible installs
- README links the skills.sh listing and install-count badge
- `install-media-tools` `install.sh` is plan-only by default; pass `--yes` to apply brew/apt. It no longer pipes remote installers into a shell, downloads unpinned `latest` binaries, or prompts for sudo

## [0.1.5] - 2026-08-15

### Changed

- Skill docs tell agents to treat `command not found` / `No such file or directory` as missing binaries (install/re-link), and to escalate sandbox permissions only on explicit permission denials
- Install pins and site catalog updated to `@v0.1.5`
- Agents must expand `<skill_directory>` (never pass it to the shell); docs add sibling-folder + standard-path discovery and `install-media-tools` `locate-skill.sh`

## [0.1.4] - 2026-08-15

### Changed

- Skill docs, agent routing, and workflows tell agents to invoke scripts by **absolute skill directory** (`uv run <skill_directory>/scripts/...`) instead of `cd` + relative `scripts/` paths — helps harnesses that do not run with the skill folder as cwd
- Install pins and marketing/site catalog updated to `@v0.1.4`

## [0.1.3] - 2026-07-16

### Added

- Agent **Always verify before deliver** protocol in `AGENTS.md`, plus **Acceptance checks** on every skill
- `scripts/verify_output.py` for post-step path/duration gates
- Semantic fixtures and tests: `cuts_3scene`, `program_gaps`, `burned_in_captions` (`scripts/generate_fixtures.py`, `tests/test_semantic.py`)
- `forced-narrative-exact` `self_test.py`; `./scripts/smoke.sh --self-test` runs program-master and FNE golden self-tests
- Verification gates on deliver / podcast / timecode / QC workflows

### Changed

- Local quality gate is the supported reliability path (`smoke.sh`, pre-push hook); GitHub Actions remains site-deploy only
- Vision analysis: `validate_analysis.py` is required before report delivery
- Docs and install pins updated to `@v0.1.3`; SUPPORT skill count corrected to 14

## [0.1.2] - 2026-07-15

### Added

- `forced-narrative-exact` skill: dense caption-band OCR discovery, agent-verified seeds, source-frame boundary refinement, Markdown/JSON/CSV/SRT delivery, and texted/textless completeness audit
- `program-master` doctor, self-test, profile-driven `run_report.py` delivery bundle, thumbnail-led PDF reports, and versioned `profiles/broadcast-default.json`
- Workflows for program-master segment reports and exact forced-narrative inventories

### Changed

- `program-master` upgraded to fade-aware separators, provenance/QC manifests, and fail-closed bundle validation
- Agent routing and docs distinguish `forced-narrative-exact` (exact burned-in dialogue) from `vision-analysis` (broader on-screen text/graphics)
- Shared `main_wrapper` now maps subprocess and runtime failures to the JSON error contract

## [0.1.1] - 2026-07-06

### Added

- **program-master** — embedded SMPTE timecode mapping from tmcd tracks (`--timecode-mode embedded`); agent-ready `compile.py` reports (`*_program_master_report.json` with `rows` + `episode` metadata)
- **vision-analysis** — `compile_forced_narrative_report.py` (`vision.compile_forced_narrative_report`) for OCR-path forced-narrative dialogue tables; agent deliverable format docs for forced narrative
- **install-media-tools** — output path reference table (workspace `.mediaskills/generated/` vs `downloads/`)

### Changed

- **All skills** — outputs resolve to **workspace root** `.mediaskills/` (walk up to `.agents/skills`), not `cwd` inside a skill folder; shared `workspace_root()` / `mediaskills_dir()` helpers in `_mediaskills_common.py`
- **`MEDIASKILLS_DATA_DIR`** — now the base for all `.mediaskills/*` subfolders (not only `generated/`)
- **program-master** `compile.py` — writes structured report JSON instead of echoing the raw manifest; Markdown table uses embedded TC and human durations
- **timecode** — docs and `calculate.py` for mapping file seconds to embedded SMPTE with exact rational fps (`30000/1001`)

### Fixed

- Download and generated outputs no longer land inside `.agents/skills/<skill>/` when agents `cd` into a skill directory

## [0.1.0] - 2026-07-05

### Added

- Initial public release of mediaskills (Agent Skills for media processing)
- Skills: install-media-tools, inspect, audio, image, video-transformation, download, timecode, speech-captions, subtitles, captions-compliance, shots, program-master, vision-analysis
- Shared JSON script contract, op namespaces, golden fixtures
- Agent routing: `AGENTS.md`, `docs/workflows/`, `docs/SCRIPT_CONTRACT.md`
- Local validation: `scripts/check.sh`, `scripts/smoke.sh`, `scripts/smoke_help.py`

[0.1.7]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.7
[0.1.6]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.6
[0.1.5]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.5
[0.1.4]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.4
[0.1.3]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.3
[0.1.2]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.2
[0.1.1]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.1
[0.1.0]: https://github.com/timelapsetech/mediaskills/releases/tag/v0.1.0
