"""The planted look-ahead oracle of the harness (#87).

A sound feed never shows a strategy a bar after ``now``. The oracle looks for one, and the
harness's verdict fails when it ever sees one.
"""

from __future__ import annotations

from datetime import datetime

from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import Data


class Oracle:
    """A planted strategy that looks for a bar after ``now``. A sound feed never shows one."""

    def __init__(self, ticker: str) -> None:
        """Start with nothing seen.

        Args:
            ticker: The ticker it trades.
        """
        self.ticker = ticker
        self.saw_future = False
        self._checked = 0
        self._tail: Bar | None = None
        self._last: datetime | None = None

    def __call__(self, data: Data, now: datetime) -> dict[str, float]:
        """Go long only if the next bar, which it shouldn't see, rises.

        Args:
            data: What the harness gives it.
            now: The time.

        Returns:
            All in the ticker before a rise it saw, else nothing.
        """
        bars = data.ticker(self.ticker)
        # Skip bars already checked at an earlier time when the prefix is unchanged (#998).
        start = (
            self._checked
            if (
                self._last is not None
                and now >= self._last
                and len(bars) >= self._checked
                and (self._checked == 0 or bars[self._checked - 1] is self._tail)
            )
            else 0
        )
        if any(datetime.fromisoformat(b.time) > now for b in bars[start:]):
            self.saw_future = True
            return {self.ticker: 1.0}
        self._checked = len(bars)
        self._tail = bars[-1] if bars else None
        self._last = now
        return {}
