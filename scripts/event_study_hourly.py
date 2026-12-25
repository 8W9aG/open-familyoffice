"""The hourly half of the event study: an instrument's bars, and a macro event's controls (#3729).

A macro event enters at the first hourly bar that opens after it. Its return is measured against
the same clock window on nearby sessions with no event. Every function here is pure.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from typing import Any

import numpy as np

from open_familyoffice.data.macro.nyse_calendar import ET

WINDOWS = ("first hour", "close", "1 day")  # a macro event's holding periods
NEAR, CONTROLS = 21, 10  # a control's distance in sessions, and the fewest controls
FX_END = time(17)  # when a currency's day ends, in New York


@dataclass(frozen=True)
class Intraday:
    """An instrument's hourly bars, with the session of each.

    Attributes:
        start: When each bar opens, in seconds since 1970.
        open: The opens.
        close: The closes.
        paid: The dividend on each bar.
        clock: Each bar's start in New York, in minutes after midnight.
        session: Each bar's session, counted from 0.
        last: The last bar of each session.
    """

    start: np.ndarray
    open: np.ndarray
    close: np.ndarray
    paid: np.ndarray
    clock: np.ndarray
    session: np.ndarray
    last: np.ndarray

    @classmethod
    def of(cls, lines: Iterable[Mapping[str, Any]], currency: bool, end: str) -> Intraday:
        """The bars of a series.

        Args:
            lines: The series' lines.
            currency: Whether a session ends at :data:`FX_END`, not at midnight.
            end: The last session to keep, YYYY-MM-DD.

        Returns:
            The bars, in time order.
        """
        latest = {line["time"]: line["values"] for line in lines}
        rows = []
        for when in sorted(latest):
            local = datetime.fromisoformat(when).astimezone(ET)
            day = local.date()
            if currency:
                day += timedelta(days=int(local.time() >= FX_END))
                while day.weekday() > 4:
                    day += timedelta(days=1)  # a weekend's bars belong to Monday
            if day.isoformat() <= end:
                rows.append((local.timestamp(), latest[when], local.hour * 60 + local.minute, day))
        number = {d: k for k, d in enumerate(sorted({r[3] for r in rows}))}
        session = np.array([number[r[3]] for r in rows])
        return cls(np.array([r[0] for r in rows]), np.array([r[1]["Open"] for r in rows]),
                   np.array([r[1]["Close"] for r in rows]),
                   np.array([r[1].get("Dividends", 0.0) for r in rows]),
                   np.array([r[2] for r in rows]), session,
                   np.searchsorted(session, np.arange(len(number)), side="right") - 1)  # fmt: skip

    def entry(self, public: float) -> int:
        """The first bar that opens after a time.

        Args:
            public: The time, in seconds since 1970.

        Returns:
            The bar. It is the number of bars when none opens after it.
        """
        return int(np.searchsorted(self.start, public, side="right"))

    def held(self, bar: int, holding: str) -> float:
        """The return from a bar's open to the end of a holding period.

        Args:
            bar: The entry bar.
            holding: One of :data:`WINDOWS`.

        Returns:
            The return with dividends, or NaN when the bars end first.
        """
        session = self.session[bar]
        if holding == WINDOWS[0]:
            out = bar
        elif holding == WINDOWS[1]:
            out = self.last[session]
        elif session + 1 < len(self.last):
            out = self.last[session + 1]
        else:
            return math.nan
        paid = self.paid[bar + 1 : out + 1].sum()  # the holder at the entry gets a later dividend
        return float((self.close[out] + paid) / self.open[bar] - 1)


def against_controls(bars: Intraday, entries: Sequence[int], avoid: set[int],
                     holding: str) -> tuple[list[float], list[float], list[int]]:  # fmt: skip
    """Each event's return less the mean of the same clock window on nearby quiet sessions.

    Args:
        bars: The instrument's bars.
        entries: The events' entry bars, one for a session.
        avoid: The sessions that can't be a control.
        holding: One of :data:`WINDOWS`.

    Returns:
        The differences, the differences over the controls' standard deviation, and the entry
        sessions. An event with fewer than :data:`CONTROLS` controls is left out.
    """
    at = {(int(s), int(c)): k for k, (s, c) in enumerate(zip(bars.session, bars.clock,
                                                              strict=True))}  # fmt: skip
    values, scaled, sessions = [], [], []
    for bar in entries:
        session, clock = int(bars.session[bar]), int(bars.clock[bar])
        own = bars.held(bar, holding)
        near = [at.get((s, clock)) for s in range(session - NEAR, session + NEAR + 1)
                if s != session and s not in avoid]  # fmt: skip
        others = [bars.held(b, holding) for b in near if b is not None]
        others = [r for r in others if math.isfinite(r)]
        if math.isfinite(own) and len(others) >= CONTROLS and (sd := statistics.stdev(others)) > 0:
            values.append(own - statistics.fmean(others))
            scaled.append(values[-1] / sd)
            sessions.append(session)
    return values, scaled, sessions
