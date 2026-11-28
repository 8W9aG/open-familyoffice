"""The dependency graphs to build, and how a graph is built from the store (#427).

A :class:`Graph` names its members: each a series in a dataset, with its own frequency and
the transform that makes it stationary. :data:`GRAPHS` holds them, and the tick pulls every
member (``tick.needs``).

:func:`build` tests each pair of members at the slower of their two frequencies, with
:func:`graph.granger_edges`. Each member's changes are read point-in-time (:func:`changes`).
Each date is read at its end, from the values public by then, by the store's one rule
(``store.known_times``). So a monthly or quarterly value enters from its release, never
from the start of its period. Both ends of a change are read in the vintage known then.
"""

from __future__ import annotations

import calendar
import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from itertools import combinations

from open_familyoffice.actions import basis
from open_familyoffice.fetchers import BACKFILL
from open_familyoffice.graph import Edge, granger_edges
from open_familyoffice.haircut import bh
from open_familyoffice.store import KNOWN, Store, known_times
from open_familyoffice.trials import Ledger, Value
from open_familyoffice.units import Source

# The frequencies a member can have, slowest first. A pair is tested at the slower one.
FREQUENCIES = ("quarterly", "monthly", "daily")
TRANSFORMS = ("log", "diff")  # a log change, or a plain difference
HORIZON = "daily"  # how often the tick pulls a member


@dataclass(frozen=True)
class Member:
    """One series of a graph.

    Attributes:
        source: The series: a dataset and its symbol.
        frequency: How often it has a new value, one of :data:`FREQUENCIES`.
        transform: How a change is taken, one of :data:`TRANSFORMS`. "log" for prices and
            levels that stay above 0, "diff" for rates, spreads and prices that can fall
            below 0.
    """

    source: Source
    frequency: str
    transform: str = "log"

    @property
    def key(self) -> str:
        """The member's name in an edge, such as "fred/DGS10"."""
        return f"{self.source.dataset}/{self.source.symbol}"


@dataclass(frozen=True)
class Graph:
    """A dependency graph's members.

    Attributes:
        name: Its name in the store, such as "macro".
        members: Its series.
    """

    name: str
    members: tuple[Member, ...]


def _fred(symbol: str, frequency: str, transform: str = "log") -> Member:  # pragma: no mutate
    """A FRED series as a member.

    Args:
        symbol: FRED's id.
        frequency: Its frequency.
        transform: Its transform.

    Returns:
        The member.
    """
    # GRAPHS calls this at import, before mutmut switches a mutant on. A test checks GRAPHS.
    return Member(Source("fred", symbol), frequency, transform)  # pragma: no mutate


def _yahoo(symbol: str, transform: str = "log") -> Member:  # pragma: no mutate
    """A daily Yahoo series as a member.

    Args:
        symbol: Yahoo's symbol.
        transform: Its transform.

    Returns:
        The member.
    """
    # GRAPHS calls this at import, before mutmut switches a mutant on. A test checks GRAPHS.
    return Member(Source("yahoo-finance", symbol), "daily", transform)  # pragma: no mutate


# The 33 members of the panel in the maintainer's post (docs/literature/economic-causality.md).
# The post groups ^IRX with the macro series, but it is Yahoo's 13-week bill yield.
GRAPHS = {
    "macro": Graph("macro", (
        _fred("BAMLH0A0HYM2", "daily", "diff"), _fred("CPIAUCSL", "monthly"),
        _fred("DCOILWTICO", "daily", "diff"), _fred("DGS10", "daily", "diff"),
        _fred("DTWEXBGS", "daily"), _fred("FEDFUNDS", "monthly", "diff"),
        _fred("GDP", "quarterly"), _fred("INDPRO", "monthly"), _fred("M2SL", "monthly"),
        _fred("T10Y2Y", "daily", "diff"), _fred("T10YIE", "daily", "diff"),
        _fred("TRFVOLUSM227NFWA", "monthly"), _fred("UNRATE", "monthly", "diff"),
        _fred("VIXCLS", "daily"), _yahoo("^IRX", "diff"),
        *(_yahoo(s) for s in ("BITO", "BTC-USD")), _yahoo("CL=F", "diff"),
        *(_yahoo(s) for s in ("EEM", "ETH-USD", "EURUSD=X", "GC=F", "HG=F", "HYG", "IWM",
                              "QQQ", "SI=F", "SMH", "SPY", "SPYD", "TLT", "USDJPY=X", "VNQ")),
    )),
}  # fmt: skip


def grid(frequency: str, first: date, last: date) -> list[date]:
    """The dates a series is read on: each weekday, each month's end or each quarter's end.

    Args:
        frequency: One of :data:`FREQUENCIES`.
        first: The earliest date.
        last: The latest date.

    Returns:
        The dates from ``first`` to ``last``, both included, in order.

    Raises:
        ValueError: The frequency is not one of :data:`FREQUENCIES`.
    """
    if frequency not in FREQUENCIES:
        raise ValueError(f"frequency {frequency!r} is not one of {', '.join(FREQUENCIES)}")
    if frequency == "daily":
        days = (first + timedelta(days=i) for i in range((last - first).days + 1))
        return [d for d in days if d.weekday() < 5]
    months = range(3, 13, 3) if frequency == "quarterly" else range(1, 13)
    ends = [date(y, m, calendar.monthrange(y, m)[1])
            for y in range(first.year, last.year + 1) for m in months]  # fmt: skip
    return [d for d in ends if first <= d <= last]


def _moment(day: date) -> float:
    """The POSIX time at which a date's reading is made: the end of that day, in UTC.

    Args:
        day: The date.

    Returns:
        00:00 UTC on the next day.
    """
    return datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp() + 86400


def events(store: Store, member: Member, as_of: datetime) -> list[tuple[float, str, float]]:
    """Each value of a member, with when it became public, as known at ``as_of``.

    FRED's lines are vintages, each with its own time of release (:data:`store.KNOWN`), so
    each one is an event. A price series' lines are put on the share basis of ``as_of``
    first (``actions.basis``), so a split doesn't show as a change. Each of its values then
    became public when its time's first line did.

    Args:
        store: The store.
        member: The member.
        as_of: The time of the build.

    Returns:
        (public at, the value's own time, the value) for each value, in order of when it
        became public. Lines that became public after ``as_of`` are left out.
    """
    records = store.records(member.source)
    delay = BACKFILL.get(member.source.dataset)
    known = known_times(records, delay)
    cutoff = as_of.timestamp()
    if any(KNOWN in line["values"] for _, line in known):
        found = [(at, line["time"], float(line["values"]["value"])) for at, line in known
                 if "value" in line["values"]]  # fmt: skip
    else:
        first: dict[datetime, float] = {}
        for at, line in known:
            first.setdefault(datetime.fromisoformat(line["time"]), at)
        found = [(first[datetime.fromisoformat(b.time)], b.time, float(b.values["Close"]))
                 for b in basis(records, as_of, delay) if "Close" in b.values]  # fmt: skip
    return sorted((e for e in found if e[0] <= cutoff), key=lambda e: e[0])


def changes(found: Sequence[tuple[float, str, float]], dates: Sequence[date],
            transform: str) -> list[float | None]:  # fmt: skip
    """A member's change at each date, from the values public by the end of that date.

    At each date, the latest value public by then is read. Its change is from the latest
    value of the date before, both read in the vintage public at this date. So a revision
    never shows as a change.

    Args:
        found: The member's :func:`events`, in order of when they became public.
        dates: The dates, in order.
        transform: "log" for a log change, "diff" for a difference.

    Returns:
        One change per date, or None at the first date with a value and before it.

    Raises:
        ValueError: The transform is not one of :data:`TRANSFORMS`, or a log change meets
            a value that isn't above 0.
    """
    if transform not in TRANSFORMS:
        raise ValueError(f"transform {transform!r} is not one of {', '.join(TRANSFORMS)}")
    values: dict[str, float] = {}
    top: str | None = None
    before: str | None = None
    pending = iter(found)
    ahead, out = next(pending, None), list[float | None]()
    for day in dates:
        moment = _moment(day)
        while ahead is not None and ahead[0] <= moment:
            _at, time, value = ahead
            values[time] = value
            top = time if top is None or time > top else top
            ahead = next(pending, None)
        if top is None or before is None:
            out.append(None)
        elif transform == "diff":
            out.append(values[top] - values[before])
        elif values[top] <= 0 or values[before] <= 0:
            raise ValueError(f"a log change needs values above 0, not {values[before]} and "
                             f"{values[top]}")  # fmt: skip
        else:
            out.append(math.log(values[top] / values[before]))
        before = top
    return out


def _slower(a: str, b: str) -> str:
    """The slower of two frequencies.

    Args:
        a: One frequency.
        b: The other.

    Returns:
        Whichever comes first in :data:`FREQUENCIES`.
    """
    return a if FREQUENCIES.index(a) <= FREQUENCIES.index(b) else b


@dataclass(frozen=True)
class Built:
    """A built graph.

    Attributes:
        edges: Every edge tested, with q across all of them.
        skipped: Each pair with too few dates, or with a series with no spread, as
            "source -> target: why".
    """

    edges: list[Edge]
    skipped: list[str]


def build(store: Store, graph: Graph, as_of: datetime) -> Built:
    """Test every pair of a graph's members, as known at ``as_of``.

    Each pair is read at the slower of its frequencies, on the dates where both members
    have a change. Its edges in both directions come from :func:`graph.granger_edges`.
    Then q is Benjamini–Hochberg across every edge of the graph, so the search is the
    whole graph.

    Args:
        store: The store.
        graph: The graph.
        as_of: The time of the build, with a time zone.

    Returns:
        The edges, and the pairs skipped.
    """
    found = {m.key: events(store, m, as_of) for m in graph.members}
    starts = [found[m.key][0][0] for m in graph.members if found[m.key]]
    if not starts:
        return Built([], [f"{a.key} -> {b.key}: no values"
                          for a, b in combinations(graph.members, 2)])  # fmt: skip
    first = datetime.fromtimestamp(min(starts), UTC).date()
    last = (as_of - timedelta(days=1)).date()
    dates = {f: grid(f, first, last) for f in FREQUENCIES}
    moved = {(m.key, f): changes(found[m.key], dates[f], m.transform)
             for m in graph.members for f in FREQUENCIES
             if FREQUENCIES.index(f) <= FREQUENCIES.index(m.frequency)}  # fmt: skip
    edges, skipped = [], []
    for a, b in combinations(graph.members, 2):
        f = _slower(a.frequency, b.frequency)
        both = [(d, x, y) for d, x, y in zip(dates[f], moved[a.key, f], moved[b.key, f],
                                             strict=True)
                if x is not None and y is not None]  # fmt: skip
        try:
            edges += granger_edges({a.key: [x for _, x, _ in both],
                                    b.key: [y for _, _, y in both]},
                                   [d.isoformat() for d, _, _ in both], f)  # fmt: skip
        except ValueError as e:  # too few dates, or a series with no spread gives no p-value
            skipped.append(f"{a.key} -> {b.key}: {e}")
    qs = bh([e.p for e in edges]) if edges else []
    pairs = zip(edges, qs, strict=True)  # pragma: no mutate, equivalent: bh keeps the length
    return Built([replace(e, q=q) for e, q in pairs], skipped)


def save(store: Store, graph: Graph, as_of: datetime, agent: str = "") -> Built:
    """Build a graph, count its search in the trial ledger, and keep it in the store.

    Each edge is one trial (#7): one ordered pair at one lag, in the family "graph-<name>".

    Args:
        store: The store.
        graph: The graph.
        as_of: The time of the build, with a time zone.
        agent: Who built it.

    Returns:
        The built graph.
    """
    built = build(store, graph, as_of)
    choices: list[dict[str, Value]] = [
        {"method": e.method, "source": e.source, "target": e.target, "lag": e.lag,
         "frequency": e.frequency} for e in built.edges]  # fmt: skip
    Ledger(store.root).add_all(f"graph-{graph.name}", choices, as_of, agent=agent)
    store.save_graph(graph.name, as_of, built.edges)
    return built
