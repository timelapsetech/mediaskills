#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: uv is required but not found on PATH." >&2
  echo "Install uv via your package manager (e.g. 'brew install uv' or 'python3 -m pip install --user uv==0.14.0')" >&2
  echo "or review the official install guide at https://docs.astral.sh/uv/getting-started/installation/" >&2
  exit 1
fi

echo "==> uv sync (dev dependencies)"
uv sync

echo "==> Sync shared libraries into skills"
uv run python scripts/sync_shared_libs.py

echo "==> Doctor (system binaries)"
if [[ -x skills/install-media-tools/scripts/doctor.sh ]]; then
  bash skills/install-media-tools/scripts/doctor.sh || true
else
  echo "(install-media-tools not yet present — skipping doctor)"
fi

echo "==> Installing local pre-push hook (quality gate; no cloud test CI)"
bash scripts/install-git-hooks.sh

echo "Bootstrap complete."
echo "  Fast loop:  ./scripts/check.sh"
echo "  Before push: ./scripts/smoke.sh"
echo "  Release:     ./scripts/smoke.sh --full --self-test"
