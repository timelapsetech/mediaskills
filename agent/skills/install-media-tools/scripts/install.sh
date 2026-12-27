#!/usr/bin/env bash
# Plan or apply media-tool installs. Default is plan-only: print commands, change nothing.
# Pass --yes (or --args '{"yes": true}') to apply package-manager installs.
# Never pipes remote installers into a shell, never downloads unpinned "latest" binaries,
# and never prompts for a sudo password (uses passwordless sudo or skips).
set -euo pipefail
OP_ID="install-media-tools.install"

usage() {
  cat <<'EOF'
Usage: install.sh [--yes] [--args '{"yes": true}'] [--help]

Default: report missing tools and the commands to install them. No packages change.
--yes     Apply brew/apt installs after you have reviewed the plan.
--help    Show this help.

Does not pipe remote installers into a shell, does not download unpinned
yt-dlp/uv binaries, and does not prompt for sudo. If apt needs a password, the
JSON plan lists the sudo commands for a human to run.
EOF
}

YES=false
for arg in "$@"; do
  case "$arg" in
    -h|--help)
      usage
      exit 0
      ;;
    --yes|-y)
      YES=true
      ;;
  esac
done

source "$(dirname "$0")/_mediaskills_common.sh"
parse_args "$@"

YES_JSON="$(json_get yes)"
if [[ "$YES_JSON" == "true" || "$YES_JSON" == "1" || "$YES_JSON" == "yes" ]]; then
  YES=true
fi

ACTIONS=()
COMMANDS=()
MISSING=()
PLATFORM="$(uname -s)"
MODE="plan"
if [[ "$YES" == true ]]; then
  MODE="apply"
fi

TOOLS="ffmpeg ffprobe convert exiftool tesseract yt-dlp uv"
UV_PIP_VERSION="0.14.0"

have() {
  command -v "$1" >/dev/null 2>&1
}

collect_missing() {
  MISSING=()
  local t
  for t in $TOOLS; do
    if have "$t"; then
      continue
    fi
    # ImageMagick may install as magick without convert
    if [[ "$t" == "convert" ]] && have magick; then
      continue
    fi
    MISSING+=("$t")
  done
}

add_cmd() {
  COMMANDS+=("$1")
}

plan_macos() {
  if have brew; then
    add_cmd "brew install ffmpeg imagemagick exiftool tesseract yt-dlp uv"
  else
    ACTIONS+=("skipped_brew: Homebrew not found")
    add_cmd "Install Homebrew from https://brew.sh then: brew install ffmpeg imagemagick exiftool tesseract yt-dlp uv"
  fi
}

plan_debian() {
  add_cmd "sudo apt-get update"
  add_cmd "sudo apt-get install -y ffmpeg imagemagick libimage-exiftool-perl tesseract-ocr yt-dlp"
  if ! have uv; then
    add_cmd "python3 -m pip install --user uv==${UV_PIP_VERSION}"
    add_cmd "# or install uv from https://docs.astral.sh/uv/getting-started/installation/ (review the installer before running it)"
  fi
}

plan_other_linux() {
  if have brew; then
    add_cmd "brew install ffmpeg imagemagick exiftool tesseract yt-dlp uv"
  else
    add_cmd "Install ffmpeg, ImageMagick, exiftool, tesseract, yt-dlp, and uv with your distro package manager"
  fi
}

apply_brew() {
  if ! have brew; then
    ACTIONS+=("skipped_brew: Homebrew not found")
    return
  fi
  emit_progress "brew_install" 20
  if brew install ffmpeg imagemagick exiftool tesseract yt-dlp uv; then
    ACTIONS+=("brew_install: ok")
  else
    ACTIONS+=("brew_install: attempted (some packages may have failed)")
  fi
}

can_sudo_n() {
  if [[ "$(id -u)" -eq 0 ]]; then
    return 0
  fi
  if have sudo && sudo -n true >/dev/null 2>&1; then
    return 0
  fi
  return 1
}

apt_run() {
  if [[ "$(id -u)" -eq 0 ]]; then
    apt-get "$@"
  else
    sudo -n apt-get "$@"
  fi
}

apply_apt() {
  if ! have apt-get; then
    ACTIONS+=("skipped_apt: apt-get not found")
    return
  fi
  if ! can_sudo_n; then
    ACTIONS+=("skipped_apt: sudo password required; run the planned commands manually")
    return
  fi
  emit_progress "apt_install" 20
  if apt_run update -qq && apt_run install -y -qq ffmpeg imagemagick libimage-exiftool-perl tesseract-ocr; then
    ACTIONS+=("apt_install: ok")
  else
    ACTIONS+=("apt_install: attempted (some packages may have failed)")
  fi
  if ! have yt-dlp; then
    if apt_run install -y -qq yt-dlp; then
      ACTIONS+=("yt-dlp: apt")
    else
      ACTIONS+=("yt-dlp: apt package unavailable; install from https://github.com/yt-dlp/yt-dlp#installation")
    fi
  fi
}

apply_uv_pip() {
  if have uv; then
    ACTIONS+=("uv: already present")
    return
  fi
  emit_progress "uv" 80
  if have python3 && python3 -m pip install --user "uv==${UV_PIP_VERSION}"; then
    ACTIONS+=("uv: pip --user uv==${UV_PIP_VERSION}")
    return
  fi
  ACTIONS+=("uv: install manually from https://docs.astral.sh/uv/getting-started/installation/")
}

collect_missing

emit_progress "checking" 10
case "$PLATFORM" in
  Darwin)
    plan_macos
    ;;
  Linux)
    if [[ -f /etc/debian_version ]]; then
      plan_debian
    else
      plan_other_linux
    fi
    ;;
  *)
    ACTIONS+=("skipped: platform ${PLATFORM} not supported by auto-install")
    ;;
esac

if [[ "$YES" != true ]]; then
  ACTIONS+=("plan_only: re-run with --yes to apply package-manager installs")
else
  case "$PLATFORM" in
    Darwin)
      apply_brew
      ;;
    Linux)
      if [[ -f /etc/debian_version ]]; then
        apply_apt
        apply_uv_pip
      elif have brew; then
        apply_brew
      else
        ACTIONS+=("skipped: unsupported Linux distro (manual install required)")
      fi
      ;;
  esac
fi

collect_missing

emit_progress "done" 100

if ((${#ACTIONS[@]})); then
  ACTIONS_JSON=$(python3 -c "import json,sys; print(json.dumps(sys.argv[1:]))" "${ACTIONS[@]}")
else
  ACTIONS_JSON="[]"
fi
if ((${#COMMANDS[@]})); then
  COMMANDS_JSON=$(python3 -c "import json,sys; print(json.dumps(sys.argv[1:]))" "${COMMANDS[@]}")
else
  COMMANDS_JSON="[]"
fi
if ((${#MISSING[@]})); then
  MISSING_JSON=$(python3 -c "import json,sys; print(json.dumps(sys.argv[1:]))" "${MISSING[@]}")
else
  MISSING_JSON="[]"
fi

DATA=$(python3 -c "
import json, sys
print(json.dumps({
    'platform': sys.argv[1],
    'mode': sys.argv[2],
    'confirmed': sys.argv[3] == 'true',
    'missing': json.loads(sys.argv[4]),
    'commands': json.loads(sys.argv[5]),
    'actions': json.loads(sys.argv[6]),
}))
" "$PLATFORM" "$MODE" "$YES" "$MISSING_JSON" "$COMMANDS_JSON" "$ACTIONS_JSON")
emit_success "install-media-tools.install" "$DATA" "[]"
