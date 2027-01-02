"""The point-in-time feed of a backtest, kept up to date as time moves on (#839).

A strategy reads each series as it was known at each bar (:func:`actions.basis`). Built from
scratch at each bar, that costs the length of the series each time. So a backtest costs its
length squared: about 30 minutes for 8,500 daily bars. :class:`Basis` indexes a series once.
As the reads move forward, it takes in only the lines that became public since the last read.
It adds only the bars that came into view. A line that changes a bar in view, or comes before
its end, rebuilds the view from that bar on (#3494). A change to the splits in view rebuilds all
of it. Each read gives the same bars as :func:`actions.basis` (``tests/test_feed.py``).
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any, Protocol

from open_familyoffice.data.markets import cups
from open_familyoffice.data.markets.actions import SPLIT, Known, basis, scaled
from open_familyoffice.storage.split_basis import carried as carried
from open_familyoffice.store.store import KNOWN, Bar, known_lines, known_times

# What a strategy may see of a series at a time, given the dataset's back-fill delay.
Feed = Callable[[Sequence[dict[str, Any]], datetime, timedelta | None], list[Bar]]
# Datasets whose bars may carry KNOWN before their own time. Examples are scheduled FOMC dates
# (#644) and a national team's next match in a cup (#1912).
SCHEDULED = frozenset({"macro-calendar", cups.DATASET})


class Basis:
    """One series' bars as known at a time, for reads whose times only move forward."""

    def __init__(self, records: Sequence[dict[str, Any]], delay: timedelta | None) -> None:
        """Index the series once: each line with when it became public, in that order.

        Args:
            records: A series' lines, in the order written (``Store.records``).
            delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        """
        lines = known_times(list(records), delay)
        public = [(at, order, line) for order, (at, line) in enumerate(lines)]
        # By when public, then order. No two share an order, so no two lines are compared.
        self.queue = sorted(public)
        self.taken = 0  # how many lines of the queue are public by the last read
        self.latest: dict[datetime, Known] = {}  # each time's line, as known by the last read
        self.raw: dict[datetime, Bar] = {}  # each time's unscaled bar, reused when no split occurs
        self.times: list[datetime] = []  # the times in self.latest, in order
        self.view: list[Bar] = []  # the bars of the first len(self.view) times, scaled
        self.last: datetime | None = None
        self.splits: dict[datetime, float] = {}  # each time's split, as known by the last read
        self.based: list[tuple[datetime, float]] = []  # the splits that the view is scaled by
        self.stale: datetime | None = None  # the earliest bar in view that a later line changed

    def at(self, t: datetime) -> list[Bar]:
        """The bars up to ``t``, as known at ``t``, on the share basis of ``t``.

        Returns the running view directly without copying it (#998). Callers must treat
        the list as read-only and must not keep it across later reads.

        Args:
            t: The time of the read, with a time zone, no earlier than the last read.

        Returns:
            The bars, as :func:`actions.basis` gives them.

        Raises:
            ValueError: ``t`` is earlier than the last read.
        """
        if self.last is not None:
            if t < self.last:
                raise ValueError(
                    "a Basis only moves forward: make a new one to read an earlier time"
                )
            if t == self.last:
                return self.view
        self.last = t
        self._take(t.timestamp())
        shown = bisect.bisect_right(self.times, t)
        found = sorted((time, ratio) for time, ratio in self.splits.items() if time <= t)
        if found != self.based:  # a new split changes the basis of every bar before it
            keep = 0
        elif self.stale is not None:  # the bars before the earliest changed bar stay (#3494)
            keep = bisect.bisect_left(self.times, self.stale)
        else:  # each new bar is after every split in view, so its factor is 1
            self.view += [self.raw[time] for time in self.times[len(self.view) : shown]]
            return self.view
        self.based, self.stale = found, None
        times = self.times[keep:shown]
        if found:
            new = [self.latest[time] for time in times]
            tail = list(map(scaled, new, _factors(new, found)))  # one factor for each bar
        else:
            tail = [self.raw[time] for time in times]
        self.view = self.view[:keep] + tail  # a new list: a reader that kept the old one sees it
        return self.view

    def _take(self, cutoff: float) -> None:
        """Take in each line that became public by ``cutoff``.

        A line can change a bar already in view, or come before the view's end. Then the
        view is stale from that bar on, and the next read builds that part again.

        Args:
            cutoff: The time of the read, in seconds since 1970.
        """
        while self.taken < len(self.queue) and self.queue[self.taken][0] <= cutoff:
            _, _, line = self.queue[self.taken]
            self.taken += 1
            time = datetime.fromisoformat(line["time"])
            # Check before insort: self.times[len(self.view) - 1] is the last bar in view.
            if self.view and time <= self.times[len(self.view) - 1]:
                self.stale = time if self.stale is None else min(self.stale, time)
            # A later line wins, as in store.known_lines: the queue is in that order.
            if time not in self.latest:
                bisect.insort(self.times, time)
            self.latest[time] = Known(time, line["values"], datetime.fromisoformat(line["seen_at"]))
            self.raw[time] = Bar(time.isoformat(), line["values"])
            if line["values"].get(SPLIT):
                self.splits[time] = line["values"][SPLIT]
            else:  # a later line with no split replaces one that had a split
                self.splits.pop(time, None)


def _factors(bars: Sequence[Known], splits: list[tuple[datetime, float]]) -> list[float]:
    """Each bar's split factor: the product of the splits that went ex after it and its seen_at.

    The splits are in time order, so the splits after a time are a suffix of them. Each
    suffix's product multiplies in the same order as :func:`actions._factors`, so the floats
    are the same. A bar costs a search, not a pass over every split (#3494).

    Args:
        bars: The bars as they were known.
        splits: The splits in view, each with its ex-date, in time order.

    Returns:
        Each bar's factor, as :func:`actions._factors` gives it.
    """
    exes = [ex for ex, _ in splits]
    ratios = [r for _, r in splits]
    after = [math.prod(ratios[k:]) for k in range(len(ratios) + 1)]
    return [after[bisect.bisect_right(exes, max(b.time, b.seen_at))] for b in bars]


def incremental() -> Feed:
    """A feed with the arguments of :func:`actions.basis`, that keeps a :class:`Basis` per series.

    It falls back to :func:`actions.basis` for a read earlier than the series' last.

    Returns:
        The feed.
    """
    kept: dict[int, tuple[Sequence[dict[str, Any]], Basis]] = {}

    def feed(records: Sequence[dict[str, Any]], t: datetime,
             delay: timedelta | None) -> list[Bar]:  # fmt: skip
        """The bars up to ``t``, as known at ``t``.

        Args:
            records: A series' lines.
            t: The time of the read.
            delay: The dataset's back-fill delay, or None.

        Returns:
            The bars.
        """
        held = kept.get(id(records))
        if held is None or held[0] is not records:
            held = kept[id(records)] = (records, Basis(records, delay))
        index = held[1]
        if index.last is not None and t < index.last:
            return basis(records, t, delay)
        return index.at(t)

    return feed


def _ahead(values: Mapping[str, float], time: datetime) -> bool:
    """Whether a bar carries :data:`KNOWN` strictly before its own time (#644).

    Args:
        values: The bar's fields.
        time: The bar's own time.

    Returns:
        True only when the bar is scheduled and known ahead of its event time.
    """
    return KNOWN in values and values[KNOWN] < time.timestamp()


def scheduled(
    records: Sequence[dict[str, Any]], t: datetime, delay: timedelta | None = None
) -> list[Bar]:
    """Bars known at ``t``, letting events with :data:`KNOWN` before their time run ahead (#644).

    A bar dated after ``t`` appears only when it carries :data:`KNOWN` strictly before its own
    time (and at or before ``t``). A bar with no :data:`KNOWN`, or known at or after its own
    time, never appears before its own time.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        t: The time of the read, with a time zone.
        delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.

    Returns:
        The bars, in time order.
    """
    out = []
    for time_iso, line in sorted(known_lines(list(records), t, delay).items()):
        time = datetime.fromisoformat(time_iso)
        values = line["values"]
        if time <= t or _ahead(values, time):
            out.append(Bar(time_iso, values))
    return out


class Scheduled:
    """One scheduled-event series as known at a time, moving forward in O(1) amortized (#644)."""

    def __init__(self, records: Sequence[dict[str, Any]], delay: timedelta | None) -> None:
        """Index the series once by each line's visibility time.

        Args:
            records: A series' lines, in the order written (``Store.records``).
            delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        """
        queue = []
        for order, (at, line) in enumerate(known_times(list(records), delay)):
            time = datetime.fromisoformat(line["time"])
            values = line["values"]
            visible = at if _ahead(values, time) else max(at, time.timestamp())
            queue.append((visible, at, order, time, line["time"], values))
        self.queue = sorted(queue)
        self.taken = 0
        self.latest: dict[datetime, tuple[float, Bar]] = {}
        self.times: list[datetime] = []
        self.view: list[Bar] = []
        self.last: datetime | None = None

    def at(self, t: datetime) -> list[Bar]:
        """The bars visible at ``t``, matching :func:`scheduled`.

        Args:
            t: The time of the read, with a time zone, no earlier than the last read.

        Returns:
            The bars, in time order. Callers must treat the list as read-only.

        Raises:
            ValueError: ``t`` is earlier than the last read.
        """
        if self.last is not None:
            if t < self.last:
                raise ValueError("a Scheduled feed only moves forward: make a new one to go back")
            if t == self.last:
                return self.view
        self.last = t
        cutoff = t.timestamp()
        dirty = False
        # Drain newly visible scheduled lines and rebuild the view only when an entry changes.
        while self.taken < len(self.queue) and self.queue[self.taken][0] <= cutoff:
            _, at, _, time, time_iso, values = self.queue[self.taken]
            self.taken += 1
            prev = self.latest.get(time)
            if prev is None:
                bisect.insort(self.times, time)
            if prev is None or at >= prev[0]:
                self.latest[time] = (at, Bar(time_iso, values))
                dirty = True
        if dirty:
            self.view = [self.latest[k][1] for k in self.times]
        return self.view


def incremental_scheduled() -> Feed:
    """An incremental feed matching :func:`scheduled`, keeping one :class:`Scheduled` per series.

    It falls back to :func:`scheduled` for a read earlier than the series' last.

    Returns:
        The feed.
    """
    kept: dict[int, tuple[Sequence[dict[str, Any]], Scheduled]] = {}

    def feed(records: Sequence[dict[str, Any]], t: datetime,
             delay: timedelta | None) -> list[Bar]:  # fmt: skip
        """The scheduled bars known at ``t``.

        Args:
            records: A series' lines.
            t: The time of the read.
            delay: The dataset's back-fill delay, or None.

        Returns:
            The bars.
        """
        held = kept.get(id(records))
        if held is None or held[0] is not records:
            held = kept[id(records)] = (records, Scheduled(records, delay))
        index = held[1]
        if index.last is not None and t < index.last:
            return scheduled(records, t, delay)
        return index.at(t)

    return feed


class Lazy(Mapping[Any, list[Bar]]):
    """A per-bar map of series that reads each source only on first access (#998)."""

    def __init__(
        self,
        records: Mapping[Any, Sequence[dict[str, Any]]],
        now: datetime,
        read: Feed,
        delays: Mapping[str, timedelta],
        *,
        events: Feed | None = None,
    ) -> None:
        """Store the sources and feed for a single bar time ``now``.

        Args:
            records: Each source's stored lines.
            now: The time of the bar.
            read: The feed function for ordinary datasets.
            delays: Each dataset's back-fill delay.
            events: Optional feed for :data:`SCHEDULED` datasets (#644).
        """
        self._records = records
        self._now = now
        self._read = read
        self._delays = delays
        self._events = events
        self._cache: dict[Any, list[Bar]] = {}

    def __getitem__(self, src: Any) -> list[Bar]:
        """Read and cache ``src`` at ``now`` on first access.

        Args:
            src: The source key.

        Returns:
            The bars of ``src`` visible at ``now``.
        """
        if src not in self._cache:
            reader = (src.dataset in SCHEDULED and self._events) or self._read
            self._cache[src] = reader(self._records[src], self._now, self._delays.get(src.dataset))
        return self._cache[src]

    def before(self, t: datetime) -> Lazy:
        """The same series as they were known at ``t``, each time with its value then (#5155).

        Args:
            t: The earlier time of the read, with a time zone.

        Returns:
            A new map, whose lists are copies that no later read changes.

        Raises:
            ValueError: ``t`` is after this map's own time, so the read would look ahead.
        """
        if t > self._now:
            raise ValueError(f"{t} is after {self._now}, the time of the read")
        lines = self._records
        return Lazy(lines, t, lambda *a: [*self._read(*a)], self._delays, events=self._events)

    def vintages(self, src: Any) -> list[Bar]:
        """Every vintage of ``src`` that is public at ``now``, not only the newest (#5189).

        A reader that dates an event in the past needs each value as it was known then, and
        ``self[src]`` has only the newest one.

        Args:
            src: The source key.

        Returns:
            One bar for each stored line, in the order that the lines became public. Its
            :data:`KNOWN` is when its line became public. None when ``src`` isn't available.
        """
        lines = known_times(list(self._records.get(src, ())), self._delays.get(src.dataset))
        cutoff = self._now.timestamp()
        seen = [(at, line) for at, line in lines
                if at <= cutoff and datetime.fromisoformat(line["time"]) <= self._now]  # fmt: skip
        seen.sort(key=lambda item: item[0])  # a stable sort: of two at one time, the later wins
        return [Bar(line["time"], {**line["values"], KNOWN: at}) for at, line in seen]

    def __iter__(self) -> Iterator[Any]:
        """Yield each available source without reading its lines.

        Returns:
            An iterator of source keys.
        """
        return iter(self._records)

    def __len__(self) -> int:
        """Count the available sources without reading them.

        Returns:
            The number of sources.
        """
        return len(self._records)


class Readings(Protocol):
    """What a strategy may read: ``strategies.Data``."""

    registry: Any  # the registry, whose currency pairs name their rates for ``carry`` (#1415)
    series: Mapping[Any, list[Any]]
    splits: Any  # gives the splits that a price series carries, or None (storage.split_basis)

    def ticker(self, ticker: str) -> list[Any]:
        """The bars of a ticker's first source.

        Args:
            ticker: The ticker's id.

        Returns:
            The bars, in time order.
        """

    def filed(self, ticker: str, field: str) -> list[Any]:
        """The bars of one field of a ticker's filings in ``sec-xbrl`` (#828).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``xbrl.NAMES``.

        Returns:
            The bars, in time order, or none.
        """

    def text(self, ticker: str, field: str) -> list[Any]:
        """The bars of one measure of a ticker's 10-K and 10-Q text in ``sec-text`` (#1255).

        Args:
            ticker: The ticker's id.
            field: The measure, one of ``filings.FIELDS``.

        Returns:
            The bars, each with ``value``, in time order, or none.
        """

    def emotion(self, ticker: str, name: str) -> list[Any]:
        """The jumps in one emotion in the news about a ticker, from ``gdelt`` (#1986).

        Args:
            ticker: The ticker's id.
            name: The emotion, one of ``emotions.EMOTIONS``.

        Returns:
            The jumps, each with ``value`` and its ``store.KNOWN``, in time order, or none.
        """

    def insider(self, ticker: str, field: str) -> list[Any]:
        """The bars of one field of a ticker's Form 4 filings in ``sec-insiders`` (#908).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``insiders.FIELDS``.

        Returns:
            The bars, each with ``value``, in time order, or none.
        """

    def article(self, ticker: str) -> str | None:
        """The title of a ticker's English Wikipedia article, whose views ``views`` reads (#1334).

        Args:
            ticker: The ticker's id.

        Returns:
            The title, or None when the ticker names no article.
        """

    def earnings(self, ticker: str, field: str) -> list[Any]:
        """The bars of one post-earnings surprise field at each Item 2.02 release (#915).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``earnings.FIELDS`` (``change`` or ``sue``).

        Returns:
            The bars, each with ``value``, in time order, or none.
        """

    def member(self, ticker: str, index: str) -> list[Any]:
        """The bars of a ticker's membership of an index (#865).

        Args:
            ticker: The ticker's id.
            index: The index, such as ``sp100``.

        Returns:
            The bars, in time order, or none.
        """

    def since(self, ticker: str, event: str) -> list[Any]:
        """Calendar days from a ticker's spin-off event date to each of its price bars (#829).

        Args:
            ticker: The ticker's id.
            event: The event, one of ``spec.EVENTS``.

        Returns:
            The bars, each with ``days``, in time order, or none.
        """

    def released(self, dataset: str, symbol: str) -> Mapping[float, float]:
        """When each bar of a series first became visible (:func:`vintages.released`, #1074).

        Args:
            dataset: The series' dataset.
            symbol: Its symbol there.

        Returns:
            Each bar's time and its first visibility, in seconds since 1970, or an empty map
            when the reader doesn't know.
        """
