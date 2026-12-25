"""The only module allowed to read the real time.

Business logic takes a `Clock`. In the world it is a `SimClock` set to simulated time;
`SystemClock` is for technical time, such as token expiry.
"""

from datetime import UTC, datetime
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime:
        """Return the current time, always in UTC."""
        ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)


class SimClock:
    """Stands still until someone moves it, and never goes back."""

    def __init__(self, start: datetime) -> None:
        self._now = _to_utc(start)

    def now(self) -> datetime:
        return self._now

    def advance_to(self, moment: datetime) -> None:
        moment = _to_utc(moment)
        if moment < self._now:
            raise ValueError("simulated time cannot go back")
        self._now = moment


def _to_utc(moment: datetime) -> datetime:
    if moment.utcoffset() is None:
        raise ValueError("a time needs a timezone")
    return moment.astimezone(UTC)
