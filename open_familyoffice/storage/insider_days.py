"""Form 4 filings summed onto a ticker's trading days, kept up to date across a run (#3494).

``strategies.Data.insider`` gives one bar at each close from the first filing on. Each bar
holds the sum of the filings since the bar before it. A run reads this at each act. Summed
again from the start at each act, it costs the length of the history each time, so a run
costs its length squared. :class:`Summed` keeps the bars of one ticker and field. It sums
only the closes and filings that came since the last read.

The feed (:class:`feed.Basis`) appends a series' new bars to the list that it gave before, or
gives a new list. So the same list, longer, has the same bars at its start. A new list sums
from the start again. A ticker with filings under two CIKs (#2531) has a list for each, and
only the last one may grow. A filing can come after the bar of its day is summed. Then the
bars from that day go into a new list. A reader that keeps a list (``tracks._extend_track``)
then sees the change.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from dataclasses import dataclass, field

from open_familyoffice.store.store import Bar

CLOSE = "Close"


@dataclass
class Summed:
    """One ticker's filings of one field, summed onto its closes, as far as they were read."""

    parts: list[Sequence[Bar]]  # each filings list that was read, the earliest window first
    prices: Sequence[Bar]  # the price bars list that was read
    sizes: list[int] = field(default_factory=list)  # each part's length when it was read
    joined: list[Bar] = field(default_factory=list)  # two or more parts, one after the other
    pos: int = 0  # how many filings are summed into the bars
    read: int = 0  # how many price bars are read
    day0: str | None = None  # the first close's day: older filings never count
    bars: list[Bar] = field(default_factory=list)
    days: list[str] = field(default_factory=list)  # each bar's day, YYYY-MM-DD
    marks: list[tuple[int, int]] = field(default_factory=list)  # (pos, read) before each bar
    keys: list[str | None] = field(default_factory=list)  # each price bar read: :func:`_key`

    def __post_init__(self) -> None:
        """Join the parts. One part is kept itself, so it grows as the feed adds to it."""
        self.sizes = [len(part) for part in self.parts]
        if len(self.parts) > 1:
            self.joined = [b for part in self.parts for b in part]

    @property
    def filings(self) -> Sequence[Bar]:
        """The filings of every part, in time order: one part itself, or the joined parts.

        Returns:
            The filings.
        """
        return self.parts[0] if len(self.parts) == 1 else self.joined

    def takes(self, parts: Sequence[Sequence[Bar]], prices: Sequence[Bar]) -> bool:
        """Whether the bars summed so far are still the bars of these lists.

        The filings must be the lists read before, and only the last one can have more bars.
        The price bars can be a new list, as the feed gives after a revised price. Then the
        bars that were read must have the same times and closes, and the new list is kept.

        Args:
            parts: The ticker's filings now, one list for each CIK window (#2531).
            prices: The ticker's price bars now.

        Returns:
            True when the bars summed so far hold, and :meth:`extend` can go on from them.
        """
        old = self.parts
        # The same lists: the cache holds the old ones, so no other list can have their id.
        if not ([id(p) for p in parts] == [id(p) for p in old]
                and [len(p) for p in parts[:-1]] == self.sizes[:-1]
                and len(parts[-1]) >= self.sizes[-1] and len(prices) >= self.read):  # fmt: skip
            return False
        if prices is not self.prices:  # each bar of a new list is read again, but not summed
            if [_key(b) for b in prices[: self.read]] != self.keys:
                return False
            self.prices = prices
        return True

    def grow(self) -> None:
        """Add the last part's new filings to the joined filings, when there are two parts."""
        last = self.parts[-1]
        if len(self.parts) > 1:
            self.joined += last[self.sizes[-1] :]
        self.sizes[-1] = len(last)

    def extend(self, name: str) -> list[Bar]:
        """Sum the closes and filings that came since the last read.

        Args:
            name: The field, one of ``insiders.FIELDS``.

        Returns:
            The bars, each with ``value``, in time order.
        """
        filings, n = self.filings, len(self.filings)
        if self.days and self.pos < n and _day(filings[self.pos]) <= self.days[-1]:
            self._back(bisect.bisect_left(self.days, _day(filings[self.pos])))
        while self.read < len(self.prices):
            bar = self.prices[self.read]
            if CLOSE not in bar.values:
                self._next(bar)
                continue
            day = _day(bar)
            if self.day0 is None:  # filings before the first close never pile up onto a bar
                self.day0 = day
                self.pos = bisect.bisect_left(filings, day, key=_day)
            if not self.bars:
                while self.pos < n and _day(filings[self.pos]) < self.day0:  # came late
                    self.pos += 1
                if self.pos == n:  # no filing yet: a later filing may still fall on this day
                    break
                if _day(filings[self.pos]) > day:  # before the first filing
                    self._next(bar)
                    continue
            self.marks.append((self.pos, self.read))
            total = 0.0
            while self.pos < n and _day(filings[self.pos]) <= day:
                total += filings[self.pos].values.get(name, 0.0)
                self.pos += 1
            self.bars.append(Bar(bar.time, {"value": total}))
            self.days.append(day)
            self._next(bar)
        return self.bars

    def _next(self, bar: Bar) -> None:
        """Count a price bar as read.

        Args:
            bar: The price bar.
        """
        self.keys.append(_key(bar))
        self.read += 1

    def _back(self, keep: int) -> None:
        """Drop the bars from ``keep`` on, so the next sums include a filing that came late.

        The kept bars go into a new list, so a reader that kept the old list sees the change.

        Args:
            keep: How many bars to keep.
        """
        self.pos, self.read = self.marks[keep]
        self.bars, self.days, self.marks = (self.bars[:keep], self.days[:keep], self.marks[:keep])
        self.keys = self.keys[: self.read]


def _day(bar: Bar) -> str:
    """A bar's day, the part of its time before the ``T``.

    Args:
        bar: The bar.

    Returns:
        The day, as YYYY-MM-DD.
    """
    return bar.time[:10]


def _key(bar: Bar) -> str | None:
    """What the sums read of a price bar: its time when it has a close.

    Args:
        bar: The price bar.

    Returns:
        The time, or None when the bar has no close.
    """
    return bar.time if CLOSE in bar.values else None


InsiderCache = dict[tuple[str, str], Summed]


def summed(cache: InsiderCache, ticker: str, name: str, parts: Sequence[Sequence[Bar]],
           prices: Sequence[Bar]) -> list[Bar]:  # fmt: skip
    """One field of a ticker's filings, summed onto each of its closes from the first filing.

    Args:
        cache: The bars summed so far, for each ticker and field, kept for one run.
        ticker: The ticker's id.
        name: The field, one of ``insiders.FIELDS``.
        parts: The ticker's filings, one list for each CIK window, each in time order, the
            earliest window first (#2531). None is no filing.
        prices: The ticker's price bars, in time order. The bars that have a close count.

    Returns:
        The bars, each with ``value``, in time order. None before the first filing on or after
        the first close.

    Examples:
        >>> filings = [Bar("2020-01-02T20:00:00+00:00", {"buys": 2.0})]
        >>> prices = [Bar(f"2020-01-0{d}T00:00:00+00:00", {"Close": 1.0}) for d in (1, 2, 3)]
        >>> [(b.time[:10], b.values["value"]) for b in summed({}, "A", "buys", [filings], prices)]
        [('2020-01-02', 2.0), ('2020-01-03', 0.0)]
    """
    run = cache.get((ticker, name))
    if not parts or not prices:
        return []
    if run is None or not run.takes(parts, prices):
        run = cache[(ticker, name)] = Summed(list(parts), prices)
    run.grow()
    return run.extend(name)
