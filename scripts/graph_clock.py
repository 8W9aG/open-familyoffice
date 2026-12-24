"""Count the graph's daily edges that the hours of the closes can make, and test them (#3882).

A source that closes later than its target holds news that the target takes in on the next day
(``closes.overlaps``). This script reads a build of the graph as of an earlier date, and:

- counts its daily edges by method, lag and kind of pair, with an overlap, without one, and with
  an unknown hour;
- refits usable Granger edges with the source moved one more day back, on the build's own dates
  and on the dates after the build. The extra day takes the overlap away and leaves a real lead of
  more than a day in place. The edges with no overlap are the comparison.

It writes only counts and rates, never a value of a series. Run it as
``papers/graph-edges-clock/README.md`` (Appendix A) says.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.graph.graph import DAILY, FDR, GRANGER, Edge, _fit, _sign_of  # noqa: E402
from open_familyoffice.graph.graphs import changes, events, graph, grid  # noqa: E402
from open_familyoffice.research import closes  # noqa: E402
from open_familyoffice.research.suggested_edges import MAX_Q  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-clock"
ALPHA = 0.05  # the level at which a refit is significant
SEED = 3882  # the seed of the control's sample
CONTROL = 2000  # the edges of the control
SHIFTS = (0, 1)  # the extra days by which a refit moves the source back
GROUPS = {True: "overlap", False: "clean", None: "unknown"}  # closes.overlaps' answers, named
MIN_ROWS = 100  # the fewest dates of a refit


def kind(key: str) -> str:
    """The kind of a daily member, by its dataset and its symbol.

    Args:
        key: The member's key.

    Returns:
        "FRED", "future", "currency", "coin", "index" or "stock".
    """
    if not key.startswith(closes.YAHOO):
        return "FRED"
    if key.removeprefix(closes.YAHOO) in closes.INDEXES:
        return "index"
    ends = {closes.FUTURE: "future", closes.PAIR: "currency", closes.COIN: "coin"}
    return next((name for end, name in ends.items() if key.endswith(end)), "stock")


def group(edge: Edge) -> str:
    """The group of a daily edge: whether its source closes later than its target.

    Args:
        edge: The edge.

    Returns:
        One of :data:`GROUPS`' names.
    """
    return GROUPS[closes.overlaps(edge.source, edge.target)]


def tally(edges: Iterable[Edge]) -> dict[str, int]:
    """The counts of some edges.

    Args:
        edges: The edges.

    Returns:
        How many were tested, are discoveries, and are held by the data (``Edge.found``), and
        the pairs with an edge that the data hold.
    """
    mine = list(edges)
    held = [e for e in mine if e.found]
    return {"tested": len(mine), "discoveries": sum(e.q <= FDR for e in mine),
            "found": len(held), "pairs": len({(e.source, e.target) for e in held}),
            "marked": sum(e.clock for e in held)}  # fmt: skip


def counts(edges: Sequence[Edge]) -> list[dict[str, Any]]:
    """The lines that count a build's daily edges.

    Args:
        edges: The build's daily edges.

    Returns:
        One line for each method and group, then for each lag, then for each kind of pair.
    """
    lines = []
    for method in sorted({e.method for e in edges}):
        mine = [(group(e), e) for e in edges if e.method == method]
        for name in GROUPS.values():
            some = [e for g, e in mine if g == name]
            lines.append({"experiment": "group", "method": method, "group": name, **tally(some)})
            lines += [{"experiment": "lag", "method": method, "group": name, "lag": lag,
                       **tally(e for e in some if e.lag == lag)}
                      for lag in sorted({e.lag for e in some})]  # fmt: skip
            pairs = Counter((kind(e.source), kind(e.target)) for e in some)
            lines += [{"experiment": "kind", "method": method, "group": name, "source": a,
                       "target": b, **tally(e for e in some
                                            if (kind(e.source), kind(e.target)) == (a, b))}
                      for a, b in sorted(pairs)]  # fmt: skip
    return lines


Moved = dict[str, list[float | None]]  # each member's daily changes on one grid
_MOVED: list[Moved] = []  # each window's changes, in a worker process


def refit(edge: Edge, moved: Moved, shift: int, share: float = 1.0,
          least: int = MIN_ROWS) -> tuple[int, float] | None:  # fmt: skip
    """One edge's test with its source moved ``shift`` more dates back.

    Args:
        edge: The edge.
        moved: Each member's changes on the window's grid.
        shift: The extra dates.
        share: The share of the shared dates to fit on, from the start.
        least: The fewest shared dates.

    Returns:
        The sign and the p-value, or None with fewer than ``least`` shared dates.
    """
    # The shift is made on the dates that both have, as the test's own lags are.
    both = [(x, y) for x, y in zip(moved[edge.source], moved[edge.target], strict=True)
            if x is not None and y is not None]  # fmt: skip
    if len(both) < least:
        return None
    both = both[: round(len(both) * share)]
    cause = np.array([x for x, _ in both])[: len(both) - shift]
    effect = np.array([y for _, y in both])[shift:]
    size, _error, p = _fit(cause, effect, edge.lag)
    return _sign_of(size), p


def _start(moved: list[Moved]) -> None:
    """Give a worker process the windows' changes.

    Args:
        moved: Each window's changes.
    """
    _MOVED[:] = moved


def _refits(edge: Edge) -> dict[str, tuple[int, float] | None]:
    """Every refit of one edge, in a worker process.

    Args:
        edge: The edge.

    Returns:
        The refits, keyed "fit" or "after" and the shift, such as "fit+1".
    """
    fit, after = _MOVED
    # The build fits on the first 80% of the dates that the two members share.
    return {f"{name}+{shift}": refit(edge, moved, shift, share)
            for name, moved, share in (("fit", fit, 0.8), ("after", after, 1.0))
            for shift in SHIFTS}  # fmt: skip


def rates(rows: Sequence[tuple[Edge, tuple[int, float] | None]]) -> dict[str, Any]:
    """How many refits keep the build's sign and are significant.

    Args:
        rows: Each edge with its refit.

    Returns:
        The refits, those with p < :data:`ALPHA` and the build's sign, and their share.
    """
    done = [(e, r) for e, r in rows if r is not None]
    kept = sum(r[0] == e.sign and r[1] < ALPHA for e, r in done)
    return {"n": len(done), "kept": kept, "rate": round(kept / len(done), 4) if done else None}


def read(store: Store, first: date, last: date, as_of: datetime, keys: set[str]) -> Moved:
    """Members' daily changes on a window, as known at a time.

    Args:
        store: The store.
        first: The window's first date.
        last: Its last date.
        as_of: The time of the reading.
        keys: The members to read.

    Returns:
        The changes, by the member's key.
    """
    days = grid(DAILY, first, last)
    return {m.key: changes(events(store, m, as_of), days, m.transform)
            for m in graph(units.load()).members if m.key in keys}  # fmt: skip


def choose(edges: Sequence[Edge]) -> list[Edge]:
    """The Granger edges to refit: one for each pair that the data hold, at its smallest p.

    Args:
        edges: The build's daily edges.

    Returns:
        Each pair's edge, in the order of the build. Then the control: a random sample of the
        edges with no overlap that are not discoveries.
    """
    best: dict[tuple[str, str], Edge] = {}
    for e in edges:
        if e.method == GRANGER and e.found:
            key = (e.source, e.target)
            if key not in best or e.p < best[key].p:
                best[key] = e
    rest = [e for e in edges if e.method == GRANGER and e.q > FDR and group(e) == GROUPS[False]]
    return [*best.values(), *random.Random(SEED).sample(rest, min(CONTROL, len(rest)))]


def summarise(rows: Sequence[tuple[Edge, dict[str, Any]]]) -> list[dict[str, Any]]:
    """The lines on the refits, by group, by kind of pair, and for the smallest q-values.

    Args:
        rows: Each edge with its refits.

    Returns:
        For each group, window and shift: a line for the group, one for its edges with q up to
        the draw's cut (``suggested_edges.MAX_Q``), two by whether the target is a traded price,
        and one for each kind of pair.
    """
    named = [(group(e) if e.found else "control", e, r) for e, r in rows]
    lines = []
    for name in sorted({n for n, _, _ in named}):
        some = [(e, r) for n, e, r in named if n == name]
        for window in ("fit", "after"):
            for shift in SHIFTS:
                got = [(e, r[f"{window}+{shift}"]) for e, r in some]
                at = {"window": window, "shift": shift, "group": name}
                lines.append({"experiment": "refit", **at, **rates(got)})
                strong = [(e, r) for e, r in got if e.q <= MAX_Q]
                lines.append({"experiment": "refit_strong", **at, **rates(strong)})
                for side in ("FRED or index", "traded price"):
                    here = [
                        (e, r)
                        for e, r in got
                        if (kind(e.target) in ("FRED", "index")) == (side == "FRED or index")
                    ]
                    lines.append({"experiment": "refit_side", **at, "side": side, **rates(here)})
                for a, b in sorted({(kind(e.source), kind(e.target)) for e, _ in some}):
                    here = [(e, r) for e, r in got if (kind(e.source), kind(e.target)) == (a, b)]
                    lines.append({"experiment": "refit_kind", **at, "source": a, "target": b,
                                  **rates(here)})  # fmt: skip
    return lines


def main(argv: Sequence[str] | None = None) -> None:
    """Count the edges, refit them, and write the results.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--build", type=Path, required=True, help="the build's edges, JSON lines")
    parser.add_argument(
        "--pcmci",
        type=Path,
        required=True,
        help="the daily PCMCI edges of the same date, which are only counted",
    )
    parser.add_argument("--store", type=Path, required=True, help="a store with the series")
    parser.add_argument("--closes", type=Path, required=True,
                        help="the output of graph_clock_measure.py")  # fmt: skip
    parser.add_argument("--until", type=datetime.fromisoformat, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, default=PAPER / "results.jsonl")
    args = parser.parse_args(argv)
    raw = [json.loads(x) for x in args.build.read_text().splitlines()]
    top = max(r["as_of"] for r in raw)
    edges = [Edge.from_dict(r) for r in raw if r["as_of"] == top and r["frequency"] == DAILY]
    built = datetime.fromisoformat(top)
    joint = [Edge.from_dict(json.loads(x)) for x in args.pcmci.read_text().splitlines()]
    lines = [json.loads(x) for x in args.closes.read_text().splitlines()]
    lines += counts([*edges, *joint])
    chosen = choose(edges)
    keys = {k for e in chosen for k in (e.source, e.target)}
    store, day = Store(args.store), timedelta(days=1)
    windows = [read(store, date(1960, 1, 1), (built - day).date(), built, keys),
               read(store, built.date(), (args.until - day).date(), args.until, keys)]  # fmt: skip
    rows, bar = [], Progress("edges refit", len(chosen))  # (#1120)
    with ProcessPoolExecutor(args.jobs, initializer=_start, initargs=(windows,)) as pool:
        for edge, got in zip(chosen, pool.map(_refits, chosen, chunksize=16), strict=True):
            rows.append((edge, got))
            bar.step()
    lines += summarise(rows)
    lines.append({"experiment": "run", "build": top, "until": args.until.isoformat(),
                  "edges": len(edges), "pcmci": len(joint), "refit": len(chosen), "seed": SEED,
                  "ran": datetime.now(UTC).date().isoformat()})  # fmt: skip
    args.out.write_text("".join(json.dumps(x) + "\n" for x in lines))


if __name__ == "__main__":
    main()
