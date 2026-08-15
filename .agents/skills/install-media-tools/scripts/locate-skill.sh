#!/usr/bin/env bash
# Locate an installed mediaskills skill directory without assuming cwd.
set -euo pipefail
OP_ID="install-media-tools.locate_skill"
source "$(dirname "$0")/_mediaskills_common.sh"

ARGS_JSON="{}"
NAME=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --skill)
      NAME="${2:-}"
      shift 2
      ;;
    --args)
      ARGS_JSON="${2:-"{}"}"
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done

if [[ -z "$NAME" ]]; then
  NAME="$(json_get skill 2>/dev/null || true)"
fi
if [[ -z "$NAME" ]]; then
  python3 -c "import json,sys; print(json.dumps({'ok': False, 'op': sys.argv[1], 'error': sys.argv[2]}))" \
    "$OP_ID" "Missing required arg: skill (pass --skill <name>)" >&2
  exit 1
fi

if [[ ! "$NAME" =~ ^[a-z0-9-]+$ ]]; then
  python3 -c "import json,sys; print(json.dumps({'ok': False, 'op': sys.argv[1], 'error': sys.argv[2]}))" \
    "$OP_ID" "Invalid skill name: ${NAME}" >&2
  exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
SKILLS_ROOT="$(cd "$HERE/../.." && pwd)"
CWD="${PWD:-.}"
HOME_DIR="${HOME:-}"

CANDIDATES=(
  "$SKILLS_ROOT/$NAME"
  "$CWD/.agents/skills/$NAME"
  "$CWD/.cursor/skills/$NAME"
  "$CWD/skills/$NAME"
)
if [[ -n "$HOME_DIR" ]]; then
  CANDIDATES+=(
    "$HOME_DIR/.agents/skills/$NAME"
    "$HOME_DIR/.cursor/skills/$NAME"
    "$HOME_DIR/.codex/skills/$NAME"
    "$HOME_DIR/.claude/skills/$NAME"
  )
fi
if [[ -n "${MEDIASKILLS_SKILLS_ROOT:-}" ]]; then
  CANDIDATES=("${MEDIASKILLS_SKILLS_ROOT%/}/$NAME" "${CANDIDATES[@]}")
fi

FOUND=""
TRIED=()
for d in "${CANDIDATES[@]}"; do
  TRIED+=("$d")
  if [[ -f "$d/SKILL.md" && -d "$d/scripts" ]]; then
    FOUND="$(cd "$d" && pwd)"
    break
  fi
done

python3 - "$OP_ID" "$NAME" "$FOUND" "${TRIED[@]}" <<'PY'
import json
import sys

op, name, found, *tried = sys.argv[1:]
data = {
    "skill": name,
    "skill_directory": found or None,
    "scripts_directory": f"{found}/scripts" if found else None,
    "tried": tried,
}
if not found:
    print(
        json.dumps(
            {
                "ok": False,
                "op": op,
                "error": (
                    f"Skill {name!r} not found. Tried standard install locations; "
                    "do not pass the literal <skill_directory> placeholder to the shell."
                ),
            }
        ),
        file=sys.stderr,
    )
    sys.exit(3)
print(json.dumps({"ok": True, "op": op, "data": data, "output_paths": [found]}))
PY
