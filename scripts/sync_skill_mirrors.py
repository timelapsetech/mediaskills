#!/usr/bin/env python3
"""Mirror canonical skills/ into .agents/skills/ and agent/skills/ (or --check for drift)."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CANONICAL = REPO_ROOT / "skills"
MIRRORS = (
    REPO_ROOT / ".agents" / "skills",
    REPO_ROOT / "agent" / "skills",
)
IGNORE_NAMES = {"__pycache__", ".DS_Store"}


def skill_names() -> list[str]:
    return sorted(
        p.name for p in CANONICAL.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()
    )


def collect_files(root: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    if not root.is_dir():
        return files
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in IGNORE_NAMES or part.endswith(".pyc") for part in rel_parts):
            continue
        if path.is_file():
            files[path.relative_to(root).as_posix()] = path.read_bytes()
    return files


def check_mirrors() -> int:
    errors: list[str] = []
    names = skill_names()
    for mirror in MIRRORS:
        if not mirror.is_dir():
            errors.append(f"Missing mirror directory: {mirror.relative_to(REPO_ROOT)}")
            continue
        mirror_names = sorted(
            p.name for p in mirror.iterdir() if p.is_dir() and p.name not in IGNORE_NAMES
        )
        if mirror_names != names:
            errors.append(
                f"Skill set mismatch in {mirror.relative_to(REPO_ROOT)}: "
                f"expected {names}, got {mirror_names}"
            )
            continue
        for name in names:
            src_files = collect_files(CANONICAL / name)
            dst_files = collect_files(mirror / name)
            for rel, src_bytes in src_files.items():
                if rel not in dst_files:
                    errors.append(f"Missing in {mirror.relative_to(REPO_ROOT)}/{name}: {rel}")
                elif dst_files[rel] != src_bytes:
                    errors.append(f"Drifted in {mirror.relative_to(REPO_ROOT)}/{name}: {rel}")
            for rel in sorted(set(dst_files) - set(src_files)):
                errors.append(f"Stale extra file in {mirror.relative_to(REPO_ROOT)}/{name}: {rel}")
    if errors:
        print(
            "Skill mirrors are out of sync with skills/. Run: python3 scripts/sync_skill_mirrors.py",
            file=sys.stderr,
        )
        for err in errors[:40]:
            print(f"  - {err}", file=sys.stderr)
        if len(errors) > 40:
            print(f"  ... and {len(errors) - 40} more", file=sys.stderr)
        return 1
    print(f"All skill mirrors in sync ({len(names)} skills across {len(MIRRORS)} mirrors).")
    return 0


def sync_mirrors() -> int:
    names = skill_names()
    changed = 0
    for mirror in MIRRORS:
        mirror.mkdir(parents=True, exist_ok=True)
        for existing in list(mirror.iterdir()):
            if existing.is_dir() and existing.name not in names and existing.name not in IGNORE_NAMES:
                shutil.rmtree(existing)
                changed += 1
        for name in names:
            src_root = CANONICAL / name
            dst_root = mirror / name
            src_files = collect_files(src_root)
            dst_files = collect_files(dst_root)

            for rel in sorted(set(dst_files) - set(src_files)):
                (dst_root / rel).unlink(missing_ok=True)
                changed += 1
            for rel, src_bytes in src_files.items():
                dst_path = dst_root / rel
                if dst_files.get(rel) != src_bytes:
                    dst_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_root / rel, dst_path)
                    changed += 1
    print(f"Synced skill mirrors ({changed} file(s) updated).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if any mirror drifts from skills/")
    args = parser.parse_args()
    if args.check:
        return check_mirrors()
    return sync_mirrors()


if __name__ == "__main__":
    raise SystemExit(main())
