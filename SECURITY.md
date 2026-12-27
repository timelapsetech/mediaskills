# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| Latest release tag | Yes |
| `main` / `master` branch | Best effort |

Install a [tagged release](https://github.com/timelapsetech/mediaskills/releases) for reproducible behavior.

## Reporting a vulnerability

**Do not** open public GitHub issues for security-sensitive reports.

Email **security@timelapsetech.com** (or open a private [GitHub security advisory](https://github.com/timelapsetech/mediaskills/security/advisories/new) if enabled) with:

- Description and impact
- Steps to reproduce
- Affected skill/script and version
- Suggested fix (if any)

We aim to acknowledge within 72 hours.

## Scope

In scope:

- Scripts that execute shell commands (`ffmpeg`, `yt-dlp`, `brew`, `apt`)
- Path traversal or unsafe file writes in script output paths
- Dependency issues in PEP 723 inline dependencies

Out of scope:

- Malicious media files used intentionally with ffmpeg (users should only process trusted assets)
- Third-party binaries (ffmpeg, yt-dlp) — report upstream
- Agent prompt injection via SKILL.md (mitigate in your agent's tool policies)

## Supply-chain & runtime hardening

- **Pinned & hash-locked Python dependencies:** Most skill scripts use Python's stdlib only (`dependencies = []`). Every script with PyPI dependencies uses exact `==` pins on an explicit allowlist enforced in CI (`tests/test_security.py`) plus a committed `uv lock --script` lockfile (`<script>.py.lock`) containing SHA-256 hashes for all direct and transitive wheels.
- **No remote shell-piping installers:** Neither shipped skills nor `scripts/bootstrap.sh` run `curl | sh` or download unpinned `"latest"` binaries. `install-media-tools/scripts/install.sh` defaults to plan-only mode and requires `--yes` to invoke system package managers.
- **CLI argument & model hardening:** `download/scripts/url.py` restricts URLs to `http(s)://` and passes `--no-exec --no-playlist --`; `image/scripts/*.py` allowlist output formats, resolve paths to absolute paths before calling ImageMagick/ExifTool, and validate OCR language codes; Whisper scripts (`speech-captions`, `captions-compliance`) restrict `--model` to official Whisper model names unless `--allow-custom-model` is explicitly passed; `forced-narrative-exact/scripts/scan_caption_band.py` refuses to wipe unsafe or non-frame directories under `--force`.
- **CI integrity:** All GitHub Actions workflows pin third-party actions to full 40-character commit SHAs with `persist-credentials: false`, and CI runs Ruff security rules (`S`), dependency allowlist checks, and skill-mirror drift checks.

## Safe usage

- Run `doctor.sh` before processing untrusted environments.
- Set `MEDIASKILLS_DATA_DIR` to an isolated directory when testing unknown inputs.
- Pin a release tag or commit SHA (`npx skills add timelapsetech/mediaskills@v0.1.6`) for reproducible production/CI installs.
- Do not pass unsanitized URLs to `download/url.py` without reviewing yt-dlp's behavior.
