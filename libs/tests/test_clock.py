import subprocess
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from common.clock import SimClock, SystemClock

ROOT = Path(__file__).resolve().parents[2]
START = datetime(2026, 1, 1, tzinfo=UTC)


def ruff(code: str, filename: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["ruff", "check", "--no-cache", "--select", "TID251", "--stdin-filename", filename, "-"],
        cwd=ROOT,
        input=code,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize(
    "code",
    [
        "from datetime import datetime\ndatetime.now()\n",
        "import datetime as dt\ndt.datetime.now(dt.UTC)\n",
        "from datetime import datetime\ndatetime.today()\n",
        "from datetime import datetime\ndatetime.utcnow()\n",
        "from datetime import date\ndate.today()\n",
        "import time\ntime.time()\n",
        "from time import time\ntime()\n",
        "import time\ntime.time_ns()\n",
    ],
)
def test_ruff_rejects_reading_the_real_time(code: str) -> None:
    result = ruff(code, "services/bank/domain/ledger.py")

    assert result.returncode == 1
    assert "common.clock" in result.stdout


def test_ruff_allows_it_only_in_the_clock_module() -> None:
    code = "from datetime import datetime\ndatetime.now()\n"

    assert ruff(code, "libs/common/clock.py").returncode == 0
    assert ruff(code, "libs/common/ids.py").returncode == 1


def test_system_clock_is_utc() -> None:
    assert SystemClock().now().tzinfo is UTC


def test_sim_clock_only_moves_when_told() -> None:
    clock = SimClock(START)
    assert clock.now() == clock.now() == START

    clock.advance_to(START + timedelta(hours=2))
    assert clock.now() == START + timedelta(hours=2)


def test_sim_clock_never_goes_back() -> None:
    clock = SimClock(START)
    with pytest.raises(ValueError, match="back"):
        clock.advance_to(START - timedelta(microseconds=1))
    assert clock.now() == START


def test_sim_clock_normalises_to_utc_and_rejects_naive_times() -> None:
    madrid = timezone(timedelta(hours=1))
    clock = SimClock(datetime(2026, 1, 1, 1, tzinfo=madrid))
    assert clock.now() == START
    assert clock.now().tzinfo is UTC

    with pytest.raises(ValueError, match="timezone"):
        SimClock(datetime(2026, 1, 1))
