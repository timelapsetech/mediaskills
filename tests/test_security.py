"""Repository-wide security guardrails: PEP 723 pinning, lockfiles, anti-patterns, Actions SHAs, mirror sync."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
WORKFLOWS_ROOT = REPO_ROOT / ".github" / "workflows"

# Explicit supply-chain allowlist for PEP 723 runtime dependencies inside skill scripts.
# Adding a new third-party package requires updating this allowlist deliberately in review.
APPROVED_SKILL_DEPENDENCIES: frozenset[str] = frozenset(
    {
        "faster-whisper",
        "numpy",
        "opencv-python-headless",
        "pillow",
        "pypdf",
        "pytesseract",
        "reportlab",
        "timecode",
    }
)

EXACT_PIN_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9][A-Za-z0-9._+-]*)$")
PEP723_BLOCK_RE = re.compile(r"# /// script\n(.*?)# ///", re.S)
DEPS_LIST_RE = re.compile(r"dependencies\s*=\s*\[(.*?)\]", re.S)
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.M)
SHA_PIN_RE = re.compile(r"^[^@]+@[0-9a-f]{40}$")

DANGEROUS_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("shell=True", re.compile(r"\bshell\s*=\s*True\b")),
    ("os.system", re.compile(r"\bos\.system\s*\(")),
    ("eval()", re.compile(r"(?<![.\w])eval\s*\(")),
    ("exec()", re.compile(r"(?<![.\w])exec\s*\(")),
    ("pickle.load", re.compile(r"\bpickle\.loads?\s*\(")),
    ("unsafe yaml.load", re.compile(r"\byaml\.load\s*\(")),
    ("curl piped to shell", re.compile(r"curl\b[^\n|]*\|\s*(?:ba)?sh\b")),
    ("wget piped to shell", re.compile(r"wget\b[^\n|]*\|\s*(?:ba)?sh\b")),
    ("unpinned latest GitHub release download", re.compile(r"releases/latest/download/")),
]


def _extract_pep723_deps(py_path: Path) -> list[str]:
    text = py_path.read_text(encoding="utf-8")
    m = PEP723_BLOCK_RE.search(text)
    if not m:
        return []
    dm = DEPS_LIST_RE.search(m.group(1))
    if not dm:
        return []
    return re.findall(r"""['"]([^'"]+)['"]""", dm.group(1))


def test_pep723_dependencies_pinned_allowlisted_and_locked():
    """Every skill script PEP 723 dependency must be exact-pinned, allowlisted, and SHA-256 locked."""
    errors: list[str] = []
    expected_lockfiles: set[Path] = set()

    for py_path in sorted(SKILLS_ROOT.glob("*/scripts/*.py")):
        if py_path.name.startswith("_"):
            continue
        deps = _extract_pep723_deps(py_path)
        rel = py_path.relative_to(REPO_ROOT)
        lock_path = py_path.with_suffix(".py.lock")

        if not deps:
            if lock_path.exists():
                errors.append(f"Orphan lockfile for zero-dep script: {lock_path.relative_to(REPO_ROOT)}")
            continue

        expected_lockfiles.add(lock_path)
        for dep in deps:
            match = EXACT_PIN_RE.fullmatch(dep.strip())
            if not match:
                errors.append(f"{rel}: dependency must use exact 'name==version' pin, got {dep!r}")
                continue
            pkg_name = match.group(1).lower().replace("_", "-")
            if pkg_name not in APPROVED_SKILL_DEPENDENCIES:
                errors.append(
                    f"{rel}: dependency {pkg_name!r} is not in APPROVED_SKILL_DEPENDENCIES"
                )

        if not lock_path.is_file():
            errors.append(
                f"{rel}: missing uv script lockfile {lock_path.relative_to(REPO_ROOT)} "
                "(generate with: uv lock --script <path>)"
            )
            continue

        lock_text = lock_path.read_text(encoding="utf-8")
        if "hash = \"sha256:" not in lock_text:
            errors.append(f"{lock_path.relative_to(REPO_ROOT)}: lockfile missing sha256 wheel hashes")
        for dep in deps:
            match = EXACT_PIN_RE.fullmatch(dep.strip())
            if match:
                pkg_name = match.group(1).lower().replace("_", "-")
                version = match.group(2)
                if f'name = "{pkg_name}"' not in lock_text or f'version = "{version}"' not in lock_text:
                    errors.append(
                        f"{lock_path.relative_to(REPO_ROOT)}: lockfile out of sync with {dep!r}"
                    )

    actual_lockfiles = set(SKILLS_ROOT.glob("*/scripts/*.py.lock"))
    for orphan in sorted(actual_lockfiles - expected_lockfiles):
        errors.append(f"Orphan lockfile: {orphan.relative_to(REPO_ROOT)}")

    assert not errors, "PEP 723 supply-chain checks failed:\n" + "\n".join(f"  - {e}" for e in errors)


def test_no_dangerous_patterns_in_skills_or_bootstrap():
    """Block shell=True, eval/exec, curl|sh, and unpinned binary downloads in shipped scripts."""
    targets: list[Path] = [REPO_ROOT / "scripts" / "bootstrap.sh"]
    for pattern in ("*/scripts/*.py", "*/scripts/*.sh"):
        targets.extend(sorted(SKILLS_ROOT.glob(pattern)))

    hits: list[str] = []
    for path in targets:
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT)
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue
            for label, regex in DANGEROUS_PATTERNS:
                if regex.search(line):
                    hits.append(f"{rel}:{lineno}: disallowed pattern '{label}': {stripped}")

    assert not hits, "Dangerous script patterns found:\n" + "\n".join(f"  - {h}" for h in hits)


def test_github_actions_pinned_to_commit_sha():
    """Every GitHub Actions `uses:` reference must pin a full 40-char commit SHA."""
    errors: list[str] = []
    for wf in sorted(WORKFLOWS_ROOT.glob("*.yml")):
        text = wf.read_text(encoding="utf-8")
        rel = wf.relative_to(REPO_ROOT)
        for ref in USES_RE.findall(text):
            if ref.startswith("./"):
                continue
            if not SHA_PIN_RE.fullmatch(ref):
                errors.append(f"{rel}: action must be pinned to 40-char commit SHA, got {ref!r}")
        if "actions/checkout@" in text and "persist-credentials: false" not in text:
            errors.append(f"{rel}: actions/checkout must set 'persist-credentials: false'")

    assert not errors, "GitHub Actions pinning check failed:\n" + "\n".join(f"  - {e}" for e in errors)


def test_skill_mirrors_in_sync():
    """Canonical skills/ and mirrored .agents/skills/ + agent/skills/ must have zero drift."""
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "sync_skill_mirrors.py"), "--check"],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    assert result.returncode == 0, result.stderr or result.stdout
