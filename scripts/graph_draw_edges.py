"""Test the graph edges that the draw can suggest, at each frequency, against like edges (#4088).

The draw suggests usable Granger edges onto tradable tickers with a small q
(``suggested_edges``). This script reads builds of the graph as of earlier dates, and refits those
edges on the dates after each build:

- **as built**, and with the source moved one more period back. A monthly value is public only
  some days after its month, so the target's month starts before the source is known. The extra
  period removes that overlap, as the extra day removes the one of the closing hours (#3882).
- against a **control of the same kind**: edges onto tradable tickers that were not discoveries.
  They have the same source, lag and frequency, and the same answer on the closing hours.
  Each candidate is compared with the rate of its own source and lag.

The interval of a lift comes from a bootstrap over whole sources, because edges from one source
share its shocks. It writes only counts and rates, never a value of a series. Run it as
``papers/graph-edges-draw/README.md`` (Appendix A) says.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections import defaultdict
from collections.abc import Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from graph_clock import ALPHA, Moved, kind, refit  # noqa: E402
from graph_clock import group as hours_group  # noqa: E402
from graph_out_of_time import MIN_ROWS  # noqa: E402
from labinacan.progress import Progress, Stages  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.graph.graph import DAILY, FDR, GRANGER, Edge  # noqa: E402
from open_familyoffice.graph.graphs import _end, changes, events, graph, grid  # noqa: E402
from open_familyoffice.graph.panel import FREQUENCIES, Member  # noqa: E402
from open_familyoffice.research.suggested_edges import MAX_Q, choose, tradable_keys  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store, known_times  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-draw"
SEED = 4088  # the seed of the control's sample and of the bootstrap
PER_STRATUM = 40  # the most control edges of one source and lag
DRAWS = 10_000  # the bootstrap's draws of the sources
NAV = "yahoo-finance/VWEHX"  # the one mutual fund: its daily value rests on stale bond prices
SHIFTS = (0, 1)  # the extra periods by which a refit moves the source back
RECENT = "2015"  # the first year of the release delays, after ALFRED's archive holds each series
Refits = dict[int, tuple[int, float] | None]  # each shift's sign and p-value
Stratum = tuple[str, int, str, str]  # a source, a lag, a frequency and a closing-hours group
Bases = dict[Stratum, list[bool]]  # whether each control edge of a stratum replicates


def stratum(edge: Edge) -> Stratum:
    """What a control edge must share with a candidate.

    Args:
        edge: The edge.

    Returns:
        Its source, its lag, its frequency, and for a daily edge its closing-hours group.
    """
    hours = hours_group(edge) if edge.frequency == DAILY else ""
    return edge.source, edge.lag, edge.frequency, hours


def read_build(path: Path, tradable: set[str]) -> tuple[datetime, list[Edge]]:
    """A build's Granger edges onto tradable tickers.

    Args:
        path: The build, JSON lines.
        tradable: The member keys of the tradable tickers.

    Returns:
        The time of the latest build in the file, and its edges.
    """
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as lines:
        for text in lines:
            row = json.loads(text)
            if row["method"] == GRANGER and row["target"] in tradable:
                rows.append(row)
    top = max(r["as_of"] for r in rows)
    return datetime.fromisoformat(top), [Edge.from_dict(r) for r in rows if r["as_of"] == top]


def best(edges: Iterable[Edge]) -> list[Edge]:
    """Each pair's edge with the smallest q that the data hold and no closing hours make.

    The paper chose its edges before the graph marked a late release (#4111) or a stale price
    (#4112). So this keeps them, and doesn't read ``Edge.usable``.

    Args:
        edges: The edges.

    Returns:
        One edge a pair, ordered as ``suggested_edges.choose`` orders them.
    """
    kept: dict[tuple[str, str], Edge] = {}
    for e in sorted(edges, key=lambda e: (e.target, e.q, e.source, e.lag)):
        if e.found and not e.clock:
            kept.setdefault((e.source, e.target), e)
    return list(kept.values())


def control(edges: Iterable[Edge], wanted: Sequence[Edge]) -> list[Edge]:
    """The control: edges that were not discoveries, of the candidates' strata.

    Args:
        edges: The build's edges onto tradable tickers.
        wanted: The candidates.

    Returns:
        At most :data:`PER_STRATUM` of each stratum, drawn at random.
    """
    strata: dict[Stratum, list[Edge]] = {stratum(e): [] for e in wanted}
    for e in edges:
        if e.q > FDR and stratum(e) in strata:
            strata[stratum(e)].append(e)
    rng = random.Random(SEED)
    return [e for s in sorted(strata)
            for e in rng.sample(strata[s], min(PER_STRATUM, len(strata[s])))]  # fmt: skip


def replicates(edge: Edge, got: tuple[int, float]) -> bool:
    """Whether a refit keeps the build's sign and is significant.

    Args:
        edge: The edge.
        got: The refit's sign and p-value.

    Returns:
        True when both hold.
    """
    return got[0] == edge.sign and got[1] < ALPHA


def interval(by_source: Sequence[Sequence[float]]) -> tuple[float, float]:
    """The 95% interval of a mean, from draws of whole sources.

    Args:
        by_source: Each source's differences.

    Returns:
        The 2.5% and 97.5% points of the mean over :data:`DRAWS` draws.
    """
    sums = np.array([sum(d) for d in by_source])
    sizes = np.array([len(d) for d in by_source])
    at = np.random.default_rng(SEED).integers(0, len(sums), (DRAWS, len(sums)))
    low, high = np.quantile(sums[at].sum(1) / sizes[at].sum(1), (0.025, 0.975))
    return round(float(low), 4), round(float(high), 4)


def bases(against: Iterable[Edge], refits: dict[Edge, Refits], shift: int) -> Bases:
    """The control's outcomes, by stratum.

    Args:
        against: The control's edges.
        refits: Each edge's refits.
        shift: The extra periods.

    Returns:
        Whether each refitted edge of a stratum replicates.
    """
    base: Bases = defaultdict(list)
    for e in against:
        if (got := refits[e][shift]) is not None:
            base[stratum(e)].append(replicates(e, got))
    return dict(base)


def compare(wanted: Sequence[Edge], base: Bases, refits: dict[Edge, Refits],
            shift: int) -> dict[str, Any]:  # fmt: skip
    """Some candidates' rate of replication, beside the control's of the same strata.

    Args:
        wanted: The candidates.
        base: The control's outcomes at the same shift (:func:`bases`).
        refits: Each edge's refits.
        shift: The extra periods.

    Returns:
        The counts, the two rates, their difference and its interval. The control's rate is the
        mean, over the candidates, of the rate of each one's stratum. A candidate with no refit
        or no control is left out, and counted.
    """
    kept, rates, signs = [], [], 0
    differences: dict[str, list[float]] = defaultdict(list)
    for e in wanted:
        got = refits[e][shift]
        if got is None or stratum(e) not in base:
            continue
        rate = statistics.fmean(base[stratum(e)])
        kept.append(replicates(e, got))
        rates.append(rate)
        signs += got[0] == e.sign
        differences[e.source].append(kept[-1] - rate)
    n = len(kept)
    line: dict[str, Any] = {"n": n, "left_out": len(wanted) - n, "sources": len(differences)}
    if not n:
        return line
    low, high = interval([differences[s] for s in sorted(differences)])
    used = {stratum(e) for e in wanted}
    return {**line, "replicated": sum(kept), "same_sign_rate": round(signs / n, 4),
            "rate": round(statistics.fmean(kept), 4),
            "control_n": sum(len(v) for s, v in base.items() if s in used),
            "control_rate": round(statistics.fmean(rates), 4),
            "lift": round(statistics.fmean(kept) - statistics.fmean(rates), 4),
            "low": low, "high": high}  # fmt: skip


def delays(store: Store, members: Iterable[Member], sources: Iterable[str]) -> list[dict[str, Any]]:
    """How long after its period each FRED source's first value is public.

    Args:
        store: The store.
        members: The graph's members.
        sources: The keys of the members to read.

    Returns:
        One line a source, with the median days from the end of the period to the release.
    """
    lines = []
    for m in members:
        if m.key not in sources:
            continue
        first: dict[str, float] = {}
        for at, line in known_times(store.records(m.source)):
            if KNOWN in line["values"] and line["time"] >= RECENT:
                first[line["time"]] = min(at, first.get(line["time"], at))
        if first:
            days = [(at - _end(time, m.frequency)) / 86400 for time, at in first.items()]
            middle = round(statistics.median(days), 1)
            lines.append({"experiment": "delay", "source": m.key, "frequency": m.frequency,
                          "n": len(days), "median_days": middle})  # fmt: skip
    return lines


def windows(store: Store, members: Iterable[Member], edges: Iterable[Edge], first: date,
            until: datetime) -> dict[str, Moved]:  # fmt: skip
    """The changes after a build of each member that some edges need.

    Args:
        store: The store.
        members: The graph's members.
        edges: The edges.
        first: The window's first date.
        until: The time of the reading. The window ends on the day before it.

    Returns:
        Each frequency's changes, by the member's key.
    """
    needed: dict[str, set[str]] = defaultdict(set)
    for e in edges:
        needed[e.frequency] |= {e.source, e.target}
    last = (until - timedelta(days=1)).date()
    dates = {f: grid(f, first, last) for f in needed}
    out: dict[str, Moved] = {f: {} for f in needed}
    for m in members:
        at = [f for f in needed if m.key in needed[f]]
        found = events(store, m, until) if at else []
        for f in at:
            out[f][m.key] = changes(found, dates[f], m.transform)
    return out


_WINDOWS: dict[str, Moved] = {}  # each frequency's changes, in a worker process


def _start(moved: dict[str, Moved]) -> None:
    """Give a worker process the changes.

    Args:
        moved: Each frequency's changes.
    """
    _WINDOWS.update(moved)


def _refits(edge: Edge) -> Refits:
    """Both refits of one edge, in a worker process.

    Args:
        edge: The edge.

    Returns:
        Each shift's sign and p-value, or None with too few dates.
    """
    return {s: refit(edge, _WINDOWS[edge.frequency], s, least=MIN_ROWS) for s in SHIFTS}


def groups(edges: Sequence[Edge]) -> dict[tuple[str, str, str], list[Edge]]:
    """The candidates, by strength, frequency and closing-hours group.

    Args:
        edges: Each pair's best usable edge.

    Returns:
        The edges of each group. "strong" has q up to the draw's cut, and "weak" the rest.
    """
    out: dict[tuple[str, str, str], list[Edge]] = defaultdict(list)
    for e in edges:
        out["strong" if e.q <= MAX_Q else "weak", e.frequency, stratum(e)[3]].append(e)
    return dict(sorted(out.items(), key=lambda x: (x[0][0], FREQUENCIES.index(x[0][1]), x[0][2])))


@dataclass(frozen=True)
class Tested:
    """One build's candidates and control, refitted on the dates after it.

    Attributes:
        built: The build's time.
        until: The end of the window after it.
        wanted: The candidates: each pair's best usable edge.
        against: The control.
        refits: Each edge's refits.
    """

    built: datetime
    until: datetime
    wanted: list[Edge]
    against: list[Edge]
    refits: dict[Edge, Refits]


def refit_build(store: Store, registry: units.Registry, path: Path, until: datetime,
               jobs: int) -> Tested:  # fmt: skip
    """Refit one build's candidates and their control.

    Args:
        store: The store.
        registry: The registry.
        path: The build.
        until: The end of the window after the build.
        jobs: The worker processes.

    Returns:
        The edges and their refits.
    """
    steps = Stages(3)  # (#1120)
    steps.next(f"read {path.name}")
    built, edges = read_build(path, tradable_keys(registry))
    wanted = best(edges)
    against = control(edges, wanted)
    chosen = [*wanted, *against]
    steps.next("read the series")
    moved = windows(store, graph(registry).members, chosen, built.date(), until)
    steps.next(f"refit {len(wanted)} candidates and {len(against)} control edges")
    refits, bar = {}, Progress(f"edges refit after {built:%Y}", len(chosen))
    with ProcessPoolExecutor(jobs, initializer=_start, initargs=(moved,)) as pool:
        for edge, got in zip(chosen, pool.map(_refits, chosen, chunksize=32), strict=True):
            refits[edge] = got
            bar.step()
    return Tested(built, until, wanted, against, refits)


def report(tested: Tested) -> list[dict[str, Any]]:
    """The lines on one build.

    Args:
        tested: The build's refitted edges.

    Returns:
        For each group and shift: a line for its pairs, and one without the mutual fund
        (:data:`NAV`). For the group up to the draw's cut, also lines for the edges that the draw
        would list (``suggested_edges.choose``), and for each source or kind of pair.
    """
    base = {shift: bases(tested.against, tested.refits, shift) for shift in SHIFTS}
    listed = set(choose(tested.wanted, {e.target for e in tested.wanted}, FREQUENCIES, marked=True))
    lines = []
    for (strength, frequency, hours), some in groups(tested.wanted).items():
        funded = [e for e in some if e.target != NAV]
        parts: list[tuple[dict[str, str], list[Edge]]] = [
            ({"experiment": "pairs"}, some), ({"experiment": "pairs_no_nav"}, funded)]  # fmt: skip
        if strength == "strong":
            draw = [e for e in some if e in listed]
            parts += [({"experiment": "listed"}, draw),
                      ({"experiment": "listed_no_nav"}, [e for e in draw if e.target != NAV]),
                      ({"experiment": "nav"}, [e for e in some if e.target == NAV])]  # fmt: skip
            ends = {(kind(e.source), kind(e.target)) for e in funded if frequency == DAILY}
            parts += [({"experiment": "kind", "source": a, "target": b},
                       [e for e in funded if (kind(e.source), kind(e.target)) == (a, b)])
                      for a, b in sorted(ends)]  # fmt: skip
            slow = {e.source for e in some if frequency != DAILY}
            parts += [({"experiment": "source", "source": x}, [e for e in some if e.source == x])
                      for x in sorted(slow)]  # fmt: skip
        lines += [{**name, "build": tested.built.date().isoformat(),
                   "until": tested.until.date().isoformat(), "strength": strength,
                   "frequency": frequency, "hours": hours, "shift": shift,
                   **compare(mine, base[shift], tested.refits, shift)}
                  for name, mine in parts for shift in SHIFTS]  # fmt: skip
    return lines


def main(argv: Sequence[str] | None = None) -> None:
    """Study each build, and write the results.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True, help="a store with the series")
    parser.add_argument("--build", nargs=2, action="append", required=True,
                        metavar=("FILE", "UNTIL"),
                        help="a build, JSON lines, and the end of the window after it")  # fmt: skip
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, default=PAPER / "results.jsonl")
    args = parser.parse_args(argv)
    lines, registry, store = [], units.load(), Store(args.store)
    slow: set[str] = set()
    for path, until in args.build:
        tested = refit_build(store, registry, Path(path), datetime.fromisoformat(until), args.jobs)
        lines += report(tested)
        slow |= {e.source for e in tested.wanted if e.frequency != DAILY}
    lines += delays(store, graph(registry).members, slow)
    lines.append({"experiment": "run", "seed": SEED, "draws": DRAWS, "per_stratum": PER_STRATUM,
                  "ran": datetime.now(UTC).date().isoformat()})  # fmt: skip
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")


if __name__ == "__main__":
    main()
