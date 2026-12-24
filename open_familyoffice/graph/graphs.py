"""The dependency graph to build, and how a graph is built from the store (#427).

A :class:`Graph` names its members: each a series in a dataset, with its own frequency and
the transform that makes it stationary. There is one graph, over every registered ticker
(:func:`graph`, #572). Its members come from the registry, so a new ticker joins the next
build, and the tick pulls every member (``tick.needs``). :data:`MACRO` keeps the first graph's
33 members, so its stored builds stay readable.

:func:`build` tests each pair of members at the slower of their two frequencies, with
:func:`graph.granger_edges`. Each member's changes are read point-in-time (:func:`changes`).
Each value is read on the date it describes, as first published (:func:`events`). So no
revision leaks in, and a publication lag, such as FRED's day for DGS10, makes no edge. The
maintainer chose this on #427: edges say which series moves which in economic time.
"""

from __future__ import annotations

import calendar
import logging
import math
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from itertools import combinations
from pathlib import Path

from open_familyoffice.data.markets.actions import basis
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.evaluation.stats.haircut import bh
from open_familyoffice.evaluation.trials import Ledger, Value
from open_familyoffice.graph import granger_pool, pcmci_parallel
from open_familyoffice.graph.granger_pool import Moved
from open_familyoffice.graph.graph import DEFAULT_SCORES, FDR, SCORES, Edge, NoSpread, pcmci_edges
from open_familyoffice.graph.graph_versions import MethodBuild, record_method
from open_familyoffice.graph.panel import FRED as FRED
from open_familyoffice.graph.panel import FREQUENCIES, Member
from open_familyoffice.graph.panel import MACRO as MACRO
from open_familyoffice.graph.panel import NAME as NAME
from open_familyoffice.graph.panel import READ as READ
from open_familyoffice.graph.panel import TRANSFORMS as TRANSFORMS
from open_familyoffice.graph.panel import Graph as Graph
from open_familyoffice.graph.panel import graph as graph
from open_familyoffice.graph.panel import members as members
from open_familyoffice.research.graph_compare import compare as compare  # re-exported
from open_familyoffice.store.store import KNOWN, Store, known_times

HORIZON = "daily"  # how often the tick pulls a member
MIN_YEARS = 10  # the history a member needs to join a joint PCMCI run (#559)
EVERY = 1000  # the Granger pairs between two progress lines in the log

log = logging.getLogger(__name__)
LOG_FORMAT = "%(asctime)s %(message)s"  # the progress lines, as the CLI and Modal print them
_clock = time.monotonic  # the seconds the log reports; a test replaces it


def grid(frequency: str, first: date, last: date) -> list[date]:
    """The dates a series is read on: each weekday, each Sunday, or each month's or quarter's end.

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
    days = (first + timedelta(days=i) for i in range((last - first).days + 1))
    if frequency == "daily":
        return [d for d in days if d.weekday() < 5]
    if frequency == "weekly":  # each Sunday, the last day of a week from Monday
        return [d for d in days if d.weekday() == 6]
    # A stop of 14 gives the same months, so that mutant is equivalent.
    months = range(3, 13, 3) if frequency == "quarterly" else range(1, 13)  # pragma: no mutate
    # The last line drops each end after ``last``, so a later stop year gives the same list.
    years = range(first.year, last.year + 1)  # pragma: no mutate
    ends = [date(y, m, calendar.monthrange(y, m)[1]) for y in years for m in months]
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

    FRED dates a monthly or quarterly observation on its period's first day. It dates a weekly
    observation on its week's last day, such as the Saturday for initial claims (ICSA). So a
    weekly observation is read at the end of its own day, as a daily one is.

    Args:
        time: The observation's own time, ISO 8601.
        frequency: The member's frequency, one of :data:`FREQUENCIES`.

    Returns:
        The POSIX time: 00:00 UTC after the day (daily or weekly), the month or the quarter.
    """
    day = datetime.fromisoformat(time).astimezone(UTC).date()
    if frequency in ("daily", "weekly"):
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
            if value is not None and at <= cutoff and at < earliest.get(time, (math.inf, 0.0))[0]:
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


def build(store: Store, graph: Graph, as_of: datetime, method: str = "granger",
          screen: Sequence[Edge] | None = None, scores: str = DEFAULT_SCORES) -> Built:  # fmt: skip
    """Test every pair of a graph's members, as known at ``as_of``, with one method.

    Each pair is read at the slower of its frequencies. For "granger", its edges in both
    directions come from :func:`graph.granger_edges`, on the dates where both members have
    a change. For "pcmci", one :func:`graph.pcmci_edges` run per frequency tests the
    members read at it, screened by ``screen`` when given (#1511). So each link is
    conditioned on the others (#428). A pair's edges come from the run at its frequency.
    Then q is Benjamini–Hochberg across every edge of the graph, so the search is the whole
    graph, for that method.

    Args:
        store: The store.
        graph: The graph.
        as_of: The time of the build, with a time zone.
        method: "granger" or "pcmci".
        screen: Granger edges that screen PCMCI's members, or None for every member.
        scores: How PCMCI transforms each series' changes, one of :data:`SCORES` (#2990).

    Returns:
        The edges, and the pairs skipped.

    Raises:
        ValueError: The method is neither, or ``scores`` is not one of :data:`SCORES`.
    """
    if method not in BUILDERS:
        raise ValueError(f"method {method!r} is not one of {', '.join(BUILDERS)}")
    if scores not in SCORES:
        raise ValueError(f"scores {scores!r} is not one of {', '.join(SCORES)}")
    start = _clock()
    log.info("%s: reading %d members as of %s", method, len(graph.members), as_of.isoformat())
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
    log.info("%s: read the members in %.0fs", method, _clock() - start)
    edges, skipped = (BUILDERS[method](graph, dates, moved, screen, scores)
                      if method == "pcmci" else BUILDERS[method](graph, dates, moved))  # fmt: skip
    log.info("%s: %d edges and %d skipped pairs in %.0fs", method, len(edges), len(skipped),
             _clock() - start)  # fmt: skip
    qs = bh([e.p for e in edges]) if edges else []
    pairs = zip(edges, qs, strict=True)  # pragma: no mutate, equivalent: bh keeps the length
    return Built([replace(e, q=q) for e, q in pairs], skipped)


def _granger(graph: Graph, dates: dict[str, list[date]], moved: Moved,
             jobs: int | None = None) -> tuple[list[Edge], list[str]]:  # fmt: skip
    """Each pair's Granger edges, on the dates where both members have a change.

    The pairs don't depend on each other, so a process pool tests them
    (:func:`granger_pool.pooled`, #1509). The results come back in the order of the pairs, so
    the edges, the skipped pairs and q are the same as with one process.

    Args:
        graph: The graph.
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.
        jobs: The worker processes. None uses every core, and runs in this process below
            :data:`pcmci_parallel.PARALLEL_MIN` pairs (:func:`pcmci_parallel.workers`).

    Returns:
        The edges, and the pairs skipped.
    """
    pairs = [(a.key, b.key, _slower(a.frequency, b.frequency))
             for a, b in combinations(graph.members, 2)]  # fmt: skip
    count = pcmci_parallel.workers(max(len(pairs), 1), jobs)
    start = _clock()

    def report(before: int, done: int) -> None:
        """Log the progress (:func:`_progress`) after a pair or a chunk.

        Args:
            before: The pairs done before the pair or the chunk.
            done: The pairs done after it.
        """
        _progress(before, done, len(pairs), _clock() - start)

    if count == 1:
        found = []
        for done, pair in enumerate(pairs, 1):
            found.append(granger_pool.granger_pair(pair, dates, moved))
            report(done - 1, done)
    else:
        found = granger_pool.pooled(pairs, dates, moved, count, report)
    edges = [e for got, _ in found for e in got]
    return edges, [why for _, why in found if why is not None]


def _progress(before: int, done: int, total: int, spent: float) -> None:
    """Log the Granger pairs done each time they pass a multiple of :data:`EVERY`.

    A chunk of pairs can pass a multiple without landing on it. So the test compares the
    pairs done before the chunk with the pairs done after it. The last pair logs nothing,
    because the build logs its end.

    Args:
        before: The pairs done before the latest pair or chunk.
        done: The pairs done after it.
        total: The pairs in the build.
        spent: The seconds since the first pair.
    """
    # done // EVERY is a whole number, so "> before / EVERY" is the same test: no mutant.
    if done < total and done // EVERY > before // EVERY:  # pragma: no mutate
        log.info("granger: %d of %d pairs in %.0fs, about %.0fs left", done, total, spent,
                 spent / done * (total - done))  # fmt: skip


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


def _screen(read: Changes, screen: Sequence[Edge] | None,
            frequency: str) -> tuple[Changes, dict[str, str]]:  # fmt: skip
    """Keep only members with a Granger discovery at ``frequency`` when screened (#1511).

    Args:
        read: Each member's changes at ``frequency``.
        screen: The Granger build's edges, or None to keep every member.
        frequency: The run's frequency.

    Returns:
        The kept members' changes, and why each screened-out member was left out.
    """
    if screen is None:
        return read, {}
    kept = {k for e in screen if e.frequency == frequency and e.q <= FDR
            for k in (e.source, e.target)}  # fmt: skip
    out = {k: f"{k} has no Granger edge with q ≤ {FDR} at {frequency}"
           for k in read if k not in kept}  # fmt: skip
    stay = {k: v for k, v in read.items() if k in kept}
    log.info("pcmci %s: screen kept %d of %d members", frequency, len(stay), len(read))
    return stay, out


def _pcmci(graph: Graph, dates: dict[str, list[date]], moved: Moved,
           screen: Sequence[Edge] | None = None,
           scores: str = DEFAULT_SCORES) -> tuple[list[Edge], list[str]]:  # fmt: skip
    """Each pair's PCMCI edges, from one run at the pair's frequency over kept members.

    When ``screen`` is given, the run keeps members with a Granger discovery (:func:`_screen`)
    on shared dates (:func:`_window`, #1511). A flat member is left out and the run repeats.

    Args:
        graph: The graph.
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.
        screen: The Granger build's edges, or None to test every member.
        scores: How to transform each series' changes before ParCorr (#2990).

    Returns:
        The edges, and the pairs skipped.
    """
    edges, skipped = [], []
    for f in FREQUENCIES:
        pairs = [(a.key, b.key) for a, b in combinations(graph.members, 2)
                 if _slower(a.frequency, b.frequency) == f]  # fmt: skip
        if not pairs:
            continue
        read = {m.key: moved[m.key, f] for m in graph.members if (m.key, f) in moved}
        read, out = _screen(read, screen, f)
        series, days, short = _window(read, dates[f])
        if short:
            log.info("pcmci %s: %d members with under %d years left out", f, len(short), MIN_YEARS)
        out.update(short)
        skipped += [f"{a} -> {b}: {out[a] if a in out else out[b]}" for a, b in pairs
                    if a in out or b in out]  # fmt: skip
        pairs = [(a, b) for a, b in pairs if a not in out and b not in out]
        while pairs:
            wanted = {p for a, b in pairs for p in ((a, b), (b, a))}
            start = _clock()
            log.info("pcmci %s: %d members on %d dates", f, len(series), len(days))
            try:
                iso = [d.isoformat() for d in days]
                edges += pcmci_edges(series, iso, f, wanted, scores=scores)
                log.info("pcmci %s: done in %.0fs", f, _clock() - start)
                break
            except NoSpread as e:  # leave the member out, and run again on the rest
                log.info("pcmci %s: %s has no spread; running again without it", f, e.name)
                skipped += [f"{a} -> {b}: {e}" for a, b in pairs if e.name in (a, b)]
                pairs = [(a, b) for a, b in pairs if e.name not in (a, b)]
                del series[e.name]
            except ValueError as e:  # too few dates, or fewer than two members left
                log.info("pcmci %s: no run: %s", f, e)
                skipped += [f"{a} -> {b}: {e}" for a, b in pairs]
                break
    return edges, skipped


BUILDERS: dict[str, Callable[..., tuple[list[Edge], list[str]]]] = {
    "granger": _granger,
    "pcmci": _pcmci,
}  # how build tests a graph, by method


def save(store: Store, graph: Graph, as_of: datetime, agent: str = "",
         record: Path | None = None, *, scores: str = DEFAULT_SCORES) -> Built:  # fmt: skip
    """Build a graph with each method, and keep each method's build as soon as it ends.

    Each method's edges have q over that method's own search (#428). When a method ends, its
    edges are counted in the trial ledger and kept as that method's build, before the next
    method starts (#1510). Granger runs first and its edges screen PCMCI's members (#1511).
    Each edge is one trial (#7): one method, ordered pair and lag, in the family
    "graph-<name>". When ``record`` is given, it writes the repo summary after each method.

    Args:
        store: The store.
        graph: The graph.
        as_of: The time of the build, with a time zone.
        agent: Who built it.
        record: Optional JSON path to record the build summary (#1512).
        scores: How PCMCI transforms each series' changes, one of :data:`SCORES` (#2990).

    Returns:
        The built graph: each method's edges, in the order of :data:`BUILDERS`, and each
        skipped pair after its method's name, such as "pcmci: a -> b: why".
    """
    edges, skipped, summaries = list[Edge](), list[str](), dict[str, MethodBuild]()
    granger: list[Edge] | None = None  # pragma: no mutate, equivalent: granger runs first
    for method in BUILDERS:
        started = _clock()
        run = build(store, graph, as_of, method, granger, scores)
        elapsed = round(_clock() - started, 1)
        if method == "granger":
            granger = run.edges
        choices: list[dict[str, Value]] = [
            {"method": e.method, "source": e.source, "target": e.target, "lag": e.lag,
             "frequency": e.frequency} for e in run.edges]  # fmt: skip
        Ledger(store.root).add_all(f"graph-{graph.name}", choices, as_of, agent=agent)
        store.save_graph(graph.name, as_of, run.edges)
        if record is not None:
            record_method(record, as_of, [m.key for m in graph.members], summaries, method,
                          run.edges, elapsed)  # fmt: skip
        log.info("%s: kept %d edges as of %s", method, len(run.edges), as_of.isoformat())
        edges += run.edges
        skipped += [f"{method}: {s}" for s in run.skipped]
    return Built(edges, skipped)
