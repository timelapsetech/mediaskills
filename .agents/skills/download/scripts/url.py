# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///

"""Download media from a URL using yt-dlp."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from _mediaskills_common import (
    EXIT_PROCESSING,
    emit_error,
    emit_progress,
    emit_success,
    main_wrapper,
    mediaskills_dir,
    require_cmd,
    validate_media_url,
)


def downloads_dir() -> Path:
    out = mediaskills_dir() / "downloads"
    out.mkdir(parents=True, exist_ok=True)
    return out


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Example: uv run url.py --url 'https://www.youtube.com/watch?v=...'",
    )
    parser.add_argument("--url", "-u", required=True, help="http(s) media URL to download")
    return parser


def newest_file(directory: Path) -> Path | None:
    files = [p for p in directory.iterdir() if p.is_file()]
    if not files:
        return None
    return max(files, key=lambda p: p.stat().st_mtime)


def main() -> None:
    args = build_parser().parse_args()
    op = "download.url"
    url = validate_media_url(args.url, op)

    out_dir = downloads_dir()
    require_cmd("yt-dlp", op)
    output_template = str(out_dir / "%(title).200B [%(id)s].%(ext)s")

    emit_progress("downloading", 20)
    out_path: Path | None = None

    common_flags = [
        "yt-dlp",
        "--no-exec",
        "--no-playlist",
        "--newline",
        "-o",
        output_template,
    ]
    result = subprocess.run(
        [*common_flags, "--print", "after_move:filepath", "--", url],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0 and result.stdout.strip():
        out_path = Path(result.stdout.strip().splitlines()[-1])
    else:
        fallback = subprocess.run(
            [*common_flags, "--", url],
            capture_output=True,
            text=True,
        )
        if fallback.returncode != 0:
            err = (fallback.stderr or result.stderr or "yt-dlp failed")[-400:]
            emit_error(op, f"yt-dlp failed: {err}", code=EXIT_PROCESSING)
        candidate = newest_file(out_dir)
        if candidate is not None:
            out_path = candidate

    emit_progress("done", 100)

    if out_path is None or not out_path.is_file():
        emit_error(op, "Download finished but output file not found", code=EXIT_PROCESSING)

    emit_success(
        op,
        {"url": url, "output_path": str(out_path), "output_dir": str(out_dir)},
        [str(out_path)],
    )


if __name__ == "__main__":
    main_wrapper(main)
