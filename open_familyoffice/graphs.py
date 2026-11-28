"""The dependency graphs to build, and how a graph is built from the store (#427).

A :class:`Graph` names its members: each a series in a dataset, with its own frequency and
the transform that makes it stationary. :data:`GRAPHS` holds them, and the tick pulls every
member (``tick.needs``).

:func:`build` tests each pair of members at the slower of their two frequencies, with
:func:`graph.granger_edges`. Each member's changes are read point-in-time (:func:`changes`).
Each value is read on the date it describes, as first published (:func:`events`). So no
revision leaks in, and a publication lag, such as FRED's day for DGS10, makes no edge. The
maintainer chose this on #427: edges say which series moves which in economic time.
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
from open_familyoffice.graph import Edge, NoSpread, granger_edges, pcmci_edges
from open_familyoffice.graph import compare as compare  # re-exported: it lives in graph
from open_familyoffice.haircut import bh
from open_familyoffice.store import KNOWN, Store, known_times
from open_familyoffice.trials import Ledger, Value
from open_familyoffice.units import Source

# The frequencies a member can have, slowest first. A pair is tested at the slower one.
FREQUENCIES = ("quarterly", "monthly", "daily")
TRANSFORMS = ("log", "diff")  # a log change, or a plain difference
HORIZON = "daily"  # how often the tick pulls a member
MIN_YEARS = 10  # the history a member needs to join a joint PCMCI run (#559)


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


def _end(time: str, frequency: str) -> float:
    """When an observation is read: the end, in UTC, of the day or period it describes.

    FRED dates a monthly or quarterly observation on its period's first day.

    Args:
        time: The observation's own time, ISO 8601.
        frequency: The member's frequency, one of :data:`FREQUENCIES`.

    Returns:
        The POSIX time: 00:00 UTC after the day, the month or the quarter.
    """
    day = datetime.fromisoformat(time).astimezone(UTC).date()
    if frequency == "daily":
        return _moment(day)
    month = day.month + 2 - (day.month - 1) % 3 if frequency == "quarterly" else day.month
    return _moment(date(day.year, month, calendar.monthrange(day.year, month)[1]))


def events(store: Store, member: Member, as_of: datetime) -> list[tuple[float, str, float]]:
    """Each observation of a member, as first published, at the date it describes.

    For FRED, each observation's earliest vintage is kept (:data:`store.KNOWN`), so a
    revision never leaks in. A price series' lines are put on the share basis of ``as_of``
    (``actions.basis``), so a split doesn't show as a change. Only observations published
    by ``as_of``, by the store's rule (``store.known_times``), are kept.

    Args:
        store: The store.
        member: The member.
        as_of: The time of the build.

    Returns:
        (read at, the observation's own time, its value) for each observation, in time
        order. It is read at the end of its own day or period (:func:`_end`).
    """
    records = store.records(member.source)
    if any(KNOWN in line["values"] for line in records):  # FRED's vintages
        cutoff, earliest = as_of.timestamp(), dict[str, tuple[float, float]]()
        for at, line in known_times(records):
            time, value = line["time"], line["values"].get("value")
            if (
                value is not None
                and at <= cutoff
                and (time not in earliest or at < earliest[time][0])
            ):
                earliest[time] = (at, float(value))
        values = {t: v for t, (_at, v) in earliest.items()}
    else:
        delay = BACKFILL.get(member.source.dataset)
        values = {b.time: float(b.values["Close"])
                  for b in basis(records, as_of, delay) if "Close" in b.values}  # fmt: skip
    return sorted((_end(t, member.frequency), t, v) for t, v in values.items())


def changes(found: Sequence[tuple[float, str, float]], dates: Sequence[date],
            transform: str) -> list[float | None]:  # fmt: skip
    """A member's change at each date, from the values read by the end of that date.

    At each date, the latest observation read by then is taken. Its change is from the
    latest observation of the date before. If a time has more than one value, the last read
    is used for both ends, so a revision never shows as a change.

    Args:
        found: The member's :func:`events`, in order of when they are read.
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
            # Each time is read once, so ">" and ">=" agree.
            top = time if top is None or time > top else top  # pragma: no mutate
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


def build(store: Store, graph: Graph, as_of: datetime, method: str = "granger") -> Built:
    """Test every pair of a graph's members, as known at ``as_of``, with one method.

    Each pair is read at the slower of its frequencies. For "granger", its edges in both
    directions come from :func:`graph.granger_edges`, on the dates where both members have
    a change. For "pcmci", one :func:`graph.pcmci_edges` run per frequency tests every
    member that can be read at it. So each link is conditioned on the others (#428). A
    pair's edges come from the run at its frequency. Then q is Benjamini–Hochberg across
    every edge of the graph, so the search is the whole graph, for that method.

    Args:
        store: The store.
        graph: The graph.
        as_of: The time of the build, with a time zone.
        method: "granger" or "pcmci".

    Returns:
        The edges, and the pairs skipped.

    Raises:
        ValueError: The method is neither.
    """
    if method not in BUILDERS:
        raise ValueError(f"method {method!r} is not one of {', '.join(BUILDERS)}")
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
    edges, skipped = BUILDERS[method](graph, dates, moved)
    qs = bh([e.p for e in edges]) if edges else []
    pairs = zip(edges, qs, strict=True)  # pragma: no mutate, equivalent: bh keeps the length
    return Built([replace(e, q=q) for e, q in pairs], skipped)


Moved = dict[tuple[str, str], list[float | None]]  # each member's changes, by (key, frequency)


def _granger(graph: Graph, dates: dict[str, list[date]],
             moved: Moved) -> tuple[list[Edge], list[str]]:  # fmt: skip
    """Each pair's Granger edges, on the dates where both members have a change.

    Args:
        graph: The graph.
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.

    Returns:
        The edges, and the pairs skipped.
    """
    edges, skipped = [], []
    for a, b in combinations(graph.members, 2):
        f = _slower(a.frequency, b.frequency)
        # changes() gives one value for each date of the grid, so the zip's lengths agree.
        both = [(d, x, y) for d, x, y in zip(dates[f], moved[a.key, f], moved[b.key, f],
                                             strict=True)  # pragma: no mutate, equivalent
                if x is not None and y is not None]  # fmt: skip
        try:
            edges += granger_edges({a.key: [x for _, x, _ in both],
                                    b.key: [y for _, _, y in both]},
                                   [d.isoformat() for d, _, _ in both], f)  # fmt: skip
        except ValueError as e:  # too few dates, or a series with no spread gives no p-value
            skipped.append(f"{a.key} -> {b.key}: {e}")
    return edges, skipped


Changes = dict[str, list[float | None]]  # each member's changes on one frequency's grid


def _window(series: Changes, days: list[date]) -> tuple[Changes, list[date], dict[str, str]]:
    """A joint run's members and dates: those with :data:`MIN_YEARS`, on the dates they share.

    PCMCI tests each link given the other members' pasts, so a run needs a sample that its
    members share (#559). A member whose changes span less than :data:`MIN_YEARS` is left out.
    The rest are cut to the window from the latest first change to the earliest last change.

    Args:
        series: Each member's changes on the frequency's grid, None where it has none.
        days: The grid.

    Returns:
        The members kept, cut to the window, the window's dates, and why each member left out
        was left out.
    """
    spans, out = {}, {}
    for key, values in series.items():
        have = [i for i, v in enumerate(values) if v is not None]
        years = (days[have[-1]] - days[have[0]]).days / 365.25 if have else 0.0
        if years < MIN_YEARS:
            out[key] = f"{key} has {years:.1f} years, fewer than {MIN_YEARS} for a joint run"
        else:
            spans[key] = (have[0], have[-1])
    if not spans:
        return {}, [], out
    first = max(a for a, _ in spans.values())
    last = min(b for _, b in spans.values())
    kept = {k: series[k][first : last + 1] for k in spans}
    return kept, days[first : last + 1], out


def _pcmci(graph: Graph, dates: dict[str, list[date]],
           moved: Moved) -> tuple[list[Edge], list[str]]:  # fmt: skip
    """Each pair's PCMCI edges, from one run at the pair's frequency over every member read at it.

    The run keeps the members with enough history, on the dates they share (:func:`_window`).
    A member with no spread in the fit is then left out too, and the run goes again. Each
    member left out has its pairs skipped, with the reason.

    Args:
        graph: The graph.
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.

    Returns:
        The edges, and the pairs skipped.
    """
    edges, skipped = [], []
    for f in FREQUENCIES:
        pairs = [(a.key, b.key) for a, b in combinations(graph.members, 2)
                 if _slower(a.frequency, b.frequency) == f]  # fmt: skip
        read = {m.key: moved[m.key, f] for m in graph.members if (m.key, f) in moved}
        series, days, out = _window(read, dates[f])
        skipped += [f"{a} -> {b}: {out[a] if a in out else out[b]}" for a, b in pairs
                    if a in out or b in out]  # fmt: skip
        pairs = [(a, b) for a, b in pairs if a not in out and b not in out]
        while pairs:
            wanted = {p for a, b in pairs for p in ((a, b), (b, a))}
            try:
                edges += pcmci_edges(series, [d.isoformat() for d in days], f, wanted)
                break
            except NoSpread as e:  # leave the member out, and run again on the rest
                skipped += [f"{a} -> {b}: {e}" for a, b in pairs if e.name in (a, b)]
                pairs = [(a, b) for a, b in pairs if e.name not in (a, b)]
                del series[e.name]
            except ValueError as e:  # too few dates, or fewer than two members left
                skipped += [f"{a} -> {b}: {e}" for a, b in pairs]
                break
    return edges, skipped


BUILDERS = {"granger": _granger, "pcmci": _pcmci}  # how build tests a graph, by method


def save(store: Store, graph: Graph, as_of: datetime, agent: str = "") -> Built:
    """Build a graph with each method, count its search in the trial ledger, and keep it.

    The version kept has every method's edges, each method's q over its own search (#428).
    Each edge is one trial (#7): one method, ordered pair and lag, in the family
    "graph-<name>".

    Args:
        store: The store.
        graph: The graph.
        as_of: The time of the build, with a time zone.
        agent: Who built it.

    Returns:
        The built graph: each method's edges, in the order of :data:`BUILDERS`, and each
        skipped pair after its method's name, such as "pcmci: a -> b: why".
    """
    runs = [build(store, graph, as_of, method) for method in BUILDERS]
    named = zip(BUILDERS, runs, strict=True)  # pragma: no mutate, equivalent: one run a method
    built = Built([e for r in runs for e in r.edges],
                  [f"{m}: {s}" for m, r in named for s in r.skipped])  # fmt: skip
    choices: list[dict[str, Value]] = [
        {"method": e.method, "source": e.source, "target": e.target, "lag": e.lag,
         "frequency": e.frequency} for e in built.edges]  # fmt: skip
    Ledger(store.root).add_all(f"graph-{graph.name}", choices, as_of, agent=agent)
    store.save_graph(graph.name, as_of, built.edges)
    return built
