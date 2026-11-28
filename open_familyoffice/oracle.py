"""The planted look-ahead oracle of the harness (#87).

A sound feed never shows a strategy a bar after ``now``. The oracle looks for one, and the
harness's verdict fails when it ever sees one.
"""

from __future__ import annotations

from datetime import datetime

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

    def __call__(self, data: Data, now: datetime) -> dict[str, float]:
        """Go long only if the next bar, which it shouldn't see, rises.

        Args:
            data: What the harness gives it.
            now: The time.

        Returns:
            All in the ticker before a rise it saw, else nothing.
        """
        bars = data.ticker(self.ticker)
        later = [b for b in bars if datetime.fromisoformat(b.time) > now]
        if later:
            self.saw_future = True
            return {self.ticker: 1.0}
        return {}
