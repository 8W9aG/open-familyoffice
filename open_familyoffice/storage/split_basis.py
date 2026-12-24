"""A filed per-share value on the share basis of the closes that a rule reads (#2311).

Yahoo divides a back-filled close by every split up to its pull. :func:`actions.basis` undoes
only the splits seen by the time of the read. So at a time before a later split, the close
already carries that split, which no bar shows yet. A per-share value from a filing carries
only the splits before its filing. A price over such a value then reads the later split: a
look-ahead that favours the stocks that rose and split.

:class:`Carried` gives the splits that the closes carry at a time. :func:`on_basis` divides a
filed per-share value by each of them that went ex after its filing, and multiplies a share
count by them. The ratio is then the one that a reader saw at the time.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from functools import partial
from typing import Any

from open_familyoffice.data.filings import xbrl
from open_familyoffice.data.markets.actions import SPLIT
from open_familyoffice.store.store import KNOWN, Bar, known_times

Splits = tuple[tuple[datetime, float], ...]  # splits, each with its ex-date, in ex-date order
# The filed fields that a split changes: a per-share value, or a share count.
SPLIT_FIELDS = (*xbrl.PER_SHARE, *xbrl.SHARE_COUNTS)


class Carried:
    """The splits that a price series' closes carry when a rule reads them (#2311).

    At a time t, :func:`basis` divides each close by the splits seen by t. A back-filled close
    was seen at its pull, after t, and Yahoo had divided it by each split up to that pull. So
    the close also carries the later splits, which no bar up to t shows. A per-share value from
    a filing carries only the splits before its filing. The two are on one basis only when the
    value is divided by each split that the close carries. Only a split after the filing counts.

    The index reads the lines once. Each read then costs a bisect.
    """

    def __init__(self, records: Sequence[dict[str, Any]], delay: timedelta | None) -> None:
        """Index each bar's lines by when they became public, and every split of the series.

        Args:
            records: A series' lines, in the order written (``Store.records``).
            delay: The dataset's back-fill delay (``fetchers.BACKFILL``), or None.
        """
        lines: dict[datetime, list[tuple[float, int, datetime]]] = {}
        splits: dict[datetime, float] = {}
        for order, (at, line) in enumerate(known_times(list(records), delay)):
            time = datetime.fromisoformat(line["time"])
            lines.setdefault(time, []).append((at, order, datetime.fromisoformat(line["seen_at"])))
            if line["values"].get(SPLIT, 0.0) > 0.0:
                splits[time] = float(line["values"][SPLIT])
        self.times = sorted(lines)
        # Each bar's lines in the order that store.known_lines takes them: the last one wins.
        self.lines = [sorted(lines[time]) for time in self.times]
        self.first = min((found[0][0] for found in self.lines), default=math.inf)
        self.splits = sorted(splits.items())

    def at(self, t: datetime) -> Splits:
        """The splits that the closes known at ``t`` carry, each with its ex-date.

        The last bar known at ``t`` has the basis of its own time or of when it was seen,
        whichever is later. Every split that went ex by then is on that basis. In a live tick, a
        bar is seen by ``t``, so these are the splits seen by ``t``.

        Args:
            t: The time of the read, with a time zone.

        Returns:
            The splits, in ex-date order. None when no bar is known at ``t``.
        """
        cutoff = t.timestamp()
        if cutoff < self.first:
            return ()
        for i in range(bisect.bisect_right(self.times, t) - 1, -1, -1):
            public = [seen for at, _, seen in self.lines[i] if at <= cutoff]
            if public:
                end = bisect.bisect_right(self.splits, (max(self.times[i], public[-1]), math.inf))
                return tuple(self.splits[:end])
        return ()


Reader = Callable[[Any], Splits]  # the splits that a source's bars carry at one time


def carried(records: Mapping[Any, Sequence[dict[str, Any]]],
            delays: Mapping[str, timedelta]) -> Callable[[datetime], Reader]:  # fmt: skip
    """A reader of the splits that each series' bars carry at a time.

    It indexes each series once (:class:`Carried`), on its first read.

    Args:
        records: Each source's stored lines.
        delays: Each dataset's back-fill delay.

    Returns:
        A function of a time. It gives a function of a source, which gives the splits, each
        with its ex-date, or none for a source with no lines (``strategies.Data.splits``).
    """
    kept: dict[Any, Carried] = {}

    def at(t: datetime, src: Any) -> Splits:
        """The splits that ``src``'s bars carry at ``t``.

        Args:
            t: The time of the read.
            src: The source key.

        Returns:
            The splits, in ex-date order.
        """
        if src not in records:
            return ()
        if src not in kept:
            kept[src] = Carried(records[src], delays.get(src.dataset))
        return kept[src].at(t)

    return lambda t: partial(at, t)


def on_basis(bars: Sequence[Bar], field: str, splits: Splits) -> list[Bar]:
    """Filed bars of a per-share field or a share count on the closes' share basis.

    Each value was filed the day before its :data:`store.KNOWN` (``fetchers.sec_xbrl``). A
    split that went ex on a later day is not in it. Each such split that the closes carry
    divides a per-share value and multiplies a share count. A bar with no
    :data:`store.KNOWN` counts as filed at its own time.

    Args:
        bars: The filed bars of ``field``, each with ``value``.
        field: One of :data:`SPLIT_FIELDS`.
        splits: The splits that the closes carry (:meth:`Carried.at`).

    Returns:
        The bars, each with ``value`` on the closes' basis.
    """
    out = []
    for bar in bars:
        known = bar.values.get(KNOWN)
        filed = (datetime.fromisoformat(bar.time) if known is None
                 else datetime.fromtimestamp(known, UTC) - timedelta(days=1)).date()  # fmt: skip
        factor = math.prod(r for ex, r in splits if ex.date() > filed)
        value = bar.values["value"] * (1 / factor if field in xbrl.PER_SHARE else factor)
        out.append(bar if factor == 1.0 else Bar(bar.time, {**bar.values, "value": value}))
    return out
