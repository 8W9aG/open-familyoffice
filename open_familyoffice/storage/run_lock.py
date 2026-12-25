"""A lock that lets one scheduled run work on the Modal Volume at a time (#3624).

Modal's ``max_containers=1`` queues a run while another one works. But a redeploy keeps the old
version's container until its run ends, beside the new version's. Two runs that write to one
Volume lose each other's changes, and the Volume has no file locks. So a run also takes this
lock, an entry of a ``modal.Dict``. A run that is cut off can leave the entry behind. So an
entry older than the longest run is dead, and the next run takes it over. A run that is cut off
during a takeover leaves a second entry, :data:`TAKEOVER`, which is dead after :data:`GUARD`.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Any, Protocol

KEY = "scheduled"  # the lock's entry
TAKEOVER = f"{KEY}:takeover"  # serialises the takeover of a dead lock
EVERY = 30.0  # the seconds between two tries
# A takeover is a few requests to the Dict, so an older TAKEOVER entry is a killed run's (#4209).
GUARD = timedelta(minutes=10)


class Entries(Protocol):
    """The methods of ``modal.Dict`` that the lock uses."""

    def get(self, key: str) -> Any:
        """The value of a key.

        Args:
            key: The key.

        Returns:
            The value, or None.
        """

    def put(self, key: str, value: Any, *, skip_if_exists: bool) -> bool:
        """Set a key.

        Args:
            key: The key.
            value: Its value.
            skip_if_exists: Whether to leave a key that exists as it is.

        Returns:
            Whether it set the key.
        """

    def pop(self, key: str, default: Any) -> Any:
        """Remove a key.

        Args:
            key: The key.
            default: What to return when the key doesn't exist.

        Returns:
            The value that it had.
        """


def _utc() -> datetime:
    """The clock's time.

    Returns:
        Now, in UTC.
    """
    return datetime.now(UTC)


def _take(entries: Entries, holder: str, longest: timedelta, now: datetime) -> bool:
    """Try once to take the lock.

    Args:
        entries: Where the lock is.
        holder: The run's id. Modal keeps it when it restarts a run, which then has the lock.
        longest: The longest time that a run can hold the lock.
        now: The time.

    Returns:
        Whether the run has the lock.
    """
    mine = {"holder": holder, "at": now.isoformat()}
    if entries.put(KEY, mine, skip_if_exists=True):
        return True
    held = entries.get(KEY)
    if held is None:  # freed since the put: the next try takes it
        return False
    if held["holder"] != holder and now - datetime.fromisoformat(held["at"]) < longest:
        return False
    if not entries.put(TAKEOVER, mine, skip_if_exists=True):
        guard = entries.get(TAKEOVER)
        if guard is not None and now - datetime.fromisoformat(guard["at"]) >= GUARD:
            # The next try takes the lock, not this one. So a second run that read the same
            # dead entry has removed it too before anyone puts a new one.
            entries.pop(TAKEOVER, None)
        return False
    try:
        current = entries.get(KEY)
        if current is not None and current != held:
            return False
        if current is not None:
            entries.pop(KEY, None)
        return entries.put(KEY, mine, skip_if_exists=True)
    finally:
        entries.pop(TAKEOVER, None)


@contextmanager
def alone(
    entries: Entries,
    holder: str,
    longest: timedelta,
    wait: timedelta,
    clock: Callable[[], datetime] = _utc,
    sleep: Callable[[float], None] = time.sleep,
) -> Iterator[bool]:
    """Hold the lock for the time of a block, after a wait for the run that has it.

    Args:
        entries: Where the lock is.
        holder: The run's id.
        longest: The longest time that a run can hold the lock.
        wait: The longest wait for it.
        clock: Gives the time.
        sleep: Waits for some seconds.

    Yields:
        True when the run has the lock. False when the wait ended first: the block must then
        do no work.
    """
    until = clock() + wait
    while not (taken := _take(entries, holder, longest, clock())) and clock() < until:
        print("another run still works on the Volume: waiting", flush=True)
        sleep(EVERY)
    try:
        yield taken
    finally:
        held = entries.get(KEY) if taken else None
        if held is not None and held["holder"] == holder:  # not one that took this one over
            entries.pop(KEY, None)
