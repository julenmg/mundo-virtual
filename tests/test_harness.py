"""The harness must hand work back when it is broken, and only then."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = Path(".claude/hooks/stop-check.sh")
TYPE_ERROR = 'balance_cents: int = "not an int"\n'


@pytest.fixture
def clone(tmp_path: Path) -> Path:
    """Copy the working tree without ignored files, like a clean clone."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    for name in filter(None, listed.split("\0")):
        source = ROOT / name
        if source.is_file():
            target = tmp_path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    return tmp_path


def run_hook(project: Path) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    return subprocess.run(
        [str(project / HOOK)],
        cwd=project,
        env=env | {"CLAUDE_PROJECT_DIR": str(project)},
        input=json.dumps({"hook_event_name": "Stop", "stop_hook_active": False}),
        capture_output=True,
        text=True,
        timeout=300,
    )


@pytest.mark.integration
def test_stop_hook_accepts_a_clean_clone(clone: Path) -> None:
    result = run_hook(clone)

    assert result.returncode == 0, result.stderr


@pytest.mark.integration
def test_stop_hook_returns_work_with_a_type_error(clone: Path) -> None:
    (clone / "libs/common/broken.py").write_text(TYPE_ERROR)

    result = run_hook(clone)

    assert result.returncode == 2
    assert "broken.py" in result.stderr
    assert "reportAssignmentType" in result.stderr


def test_settings_wire_the_hook_and_the_deny_rules() -> None:
    settings = json.loads((ROOT / ".claude/settings.json").read_text())

    command = settings["hooks"]["Stop"][0]["hooks"][0]["command"]
    assert command.endswith(str(HOOK))
    assert os.access(ROOT / HOOK, os.X_OK)

    deny = settings["permissions"]["deny"]
    assert "Read(.env)" in deny
    assert "Bash(git push * main)" in deny
    assert "Bash(git push *:main)" in deny
