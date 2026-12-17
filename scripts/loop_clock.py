"""The UTC times that the agent loop prints and logs (#1811).

``scripts/loop_stream.py`` starts each line of a run with :func:`stamp`, and writes
:func:`stamp_ms` times into the event and result logs. ``scripts/agent_loop_worktree.sh``'s
``say()`` writes the same form as :data:`STAMP_FORMAT` with ``date -u``.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

# The form of the UTC time at the start of each line that the loop prints (#1811).
# agent_loop_worktree.sh's say() uses the same form with date -u; a test checks they match.
STAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
Clock = Callable[[], datetime]


def utc_now() -> datetime:
    """Return the time now, in UTC.

    Returns:
        A datetime with the UTC time zone.
    """
    return datetime.now(UTC)


def stamp(moment: datetime) -> str:
    """Return ``moment`` in UTC as :data:`STAMP_FORMAT`, to the second.

    Args:
        moment: A datetime with a time zone.

    Returns:
        A time such as ``2026-12-03T17:50:40Z``.
    """
    return moment.astimezone(UTC).strftime(STAMP_FORMAT)


def stamp_ms(moment: datetime) -> str:
    """Return ``moment`` in UTC, to the millisecond, for the event and result logs.

    Args:
        moment: A datetime with a time zone.

    Returns:
        A time such as ``2026-12-03T17:50:40.123Z``.
    """
    utc = moment.astimezone(UTC)
    return f"{utc.strftime('%Y-%m-%dT%H:%M:%S')}.{utc.microsecond // 1000:03d}Z"


def duration_text(seconds: float) -> str:
    """Return a run's length in a short form for the summary line.

    Args:
        seconds: The length of the run, in seconds.

    Returns:
        ``42 s`` under one minute, else the whole minutes, such as ``41 min``.
    """
    if seconds < 60:
        return f"{int(seconds)} s"
    return f"{int(seconds // 60)} min"
