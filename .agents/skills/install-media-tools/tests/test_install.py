"""Tests for install-media-tools bash scripts."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
from tests.helpers import parse_json_stdout  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_DIR / "scripts"


@pytest.fixture(scope="module", autouse=True)
def sync_common():
    subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "sync_shared_libs.py")],
        check=True,
        cwd=REPO_ROOT,
    )


def run_bash(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(script), *args],
        capture_output=True,
        text=True,
        cwd=script.parent,
    )


def test_doctor():
    result = run_bash(SCRIPTS / "doctor.sh")
    assert result.returncode == 0, result.stderr
    data = parse_json_stdout(result)
    assert data["ok"] is True
    assert data["op"] == "install-media-tools.doctor"
    assert "healthy" in data["data"]
    assert isinstance(data["data"]["installed"], list)
    assert isinstance(data["data"]["missing"], list)
    assert "platform" in data["data"]


def test_detect_tools():
    result = run_bash(SCRIPTS / "detect-tools.sh")
    assert result.returncode == 0, result.stderr
    data = parse_json_stdout(result)
    assert data["ok"] is True
    assert data["op"] == "install-media-tools.detect_tools"
    assert isinstance(data["data"]["tools"], list)


def test_which_ffmpeg():
    result = run_bash(SCRIPTS / "which.sh", "--tool", "ffmpeg")
    assert result.returncode == 0, result.stderr
    data = parse_json_stdout(result)
    assert data["ok"] is True
    assert data["data"]["tool"] == "ffmpeg"


def test_locate_skill_inspect():
    result = run_bash(SCRIPTS / "locate-skill.sh", "--skill", "inspect")
    assert result.returncode == 0, result.stderr
    data = parse_json_stdout(result)
    assert data["ok"] is True
    assert data["op"] == "install-media-tools.locate_skill"
    assert data["data"]["skill"] == "inspect"
    found = Path(data["data"]["skill_directory"])
    assert (found / "SKILL.md").is_file()
    assert (found / "scripts" / "describe.py").is_file()


def test_locate_skill_missing_name():
    result = run_bash(SCRIPTS / "locate-skill.sh")
    assert result.returncode == 1
    err = json.loads(result.stderr.strip().splitlines()[-1])
    assert err["ok"] is False


def test_install_syntax():
    result = subprocess.run(
        ["bash", "-n", str(SCRIPTS / "install.sh")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_install_help():
    result = run_bash(SCRIPTS / "install.sh", "--help")
    assert result.returncode == 0, result.stderr
    assert "Default:" in result.stdout
    assert "--yes" in result.stdout


def test_install_plan_is_default_and_safe():
    source = (SCRIPTS / "install.sh").read_text()
    assert "curl -fsSL https://astral.sh/uv/install.sh | sh" not in source
    assert "releases/latest/download/yt-dlp" not in source
    assert "pip install --user uv\n" not in source
    assert 'pip install --user "uv==${UV_PIP_VERSION}"' in source
    result = run_bash(SCRIPTS / "install.sh")
    assert result.returncode == 0, result.stderr
    data = parse_json_stdout(result)
    assert data["ok"] is True
    assert data["op"] == "install-media-tools.install"
    assert data["data"]["mode"] == "plan"
    assert data["data"]["confirmed"] is False
    assert "platform" in data["data"]
    assert isinstance(data["data"]["commands"], list)
    assert isinstance(data["data"]["missing"], list)


@pytest.mark.skipif(
    not os.environ.get("MEDIASKILLS_RUN_INSTALL"),
    reason="Set MEDIASKILLS_RUN_INSTALL=1 to run install.sh --yes smoke test",
)
def test_install_smoke():
    result = run_bash(SCRIPTS / "install.sh", "--yes")
    assert result.returncode == 0, result.stderr
    data = parse_json_stdout(result)
    assert data["ok"] is True
    assert data["op"] == "install-media-tools.install"
    assert data["data"]["mode"] == "apply"
    assert data["data"]["confirmed"] is True
    assert "platform" in data["data"]
