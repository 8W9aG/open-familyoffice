"""Refit the dependency graph's edges after the build that found them (#2437).

A build of the ``all`` graph as of an earlier date sees only the data known then
(``open-familyoffice graph --as-of``). This script refits each of its edges on the data from that
date to the latest day. It uses the build's own test (``graph._fit``) on the same changes
(``graphs.events`` and ``graphs.changes``). An edge "keeps its sign" when the refit's sign is
the build's. It "replicates" when it also has p < :data:`ALPHA` after the build.

The groups are the usable edges, the discoveries that are not usable, and a control. The control
is a random sample of the other edges. When it is given the latest build of the Volume, the
script also counts the early build's usable edges that are still usable there.

With ``--refit pcmci`` it refits the build's PCMCI edges with PCMCI itself (#2598), not with
the bivariate regression. Each frequency's run has the members of the build's run at that
frequency, so the conditioning set is the same. PC1 finds the parents again on the window
after the build, and MCI tests each edge given them.

It writes only counts and rates to ``papers/graph-edges-out-of-time/results.jsonl``, never a
value of a series. Run it as ``papers/graph-edges-out-of-time/README.md`` (Appendix A) says.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import random
import statistics
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from labinacan.progress import Progress, Stages  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.graph import pcmci_parallel  # noqa: E402
from open_familyoffice.graph.graph import (  # noqa: E402
    FDR,
    LAGS,
    MISSING,
    SCORES,
    Edge,
    _fit,
    _mci,
    _sign_of,
    _spread,
)
from open_familyoffice.graph.graphs import NAME, changes, events, graph, grid  # noqa: E402
from open_familyoffice.graph.panel import FREQUENCIES, Member  # noqa: E402
from open_familyoffice.research.suggested_edges import tradable_keys  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-out-of-time"
ALPHA = 0.05  # the level at which a refit after the build counts as significant
CONTROL = 20_000  # the edges that are not discoveries, sampled for each method's control
SEED = 2437  # the control sample's seed
MIN_ROWS = 3 * LAGS + 1  # the fewest dates a refit needs, as graph._split asks of a period
# The q-value bins of the build, as (low, high]: the first bin starts at 0, included.
BINS = ((0.0, 0.001), (0.001, 0.01), (0.01, FDR), (FDR, 0.5), (0.5, 1.0))
GROUPS = ("usable", "discovery", "control")  # the groups, in the order of the figures
EDGE_YEAR = 365  # days: a PCMCI refit leaves out a member with no change this near an end
REFITS = ("bivariate", "pcmci")  # how an edge is refitted after the build (#2598)


def group(edge: Edge) -> str:
    """The group of an edge of the early build.

    Args:
        edge: The edge.

    Returns:
        "usable", "discovery" (q at most the FDR but not usable) or "control".
    """
    if edge.usable:
        return "usable"
    return "discovery" if edge.q <= FDR else "control"


def pick(edges: Sequence[Edge], control: int, seed: int) -> list[Edge]:
    """Every discovery, and a seeded random sample of the other edges of each method.

    Args:
        edges: The early build's edges.
        control: The size of each method's sample of edges that are not discoveries.
        seed: The sample's seed.

    Returns:
        The edges to refit.
    """
    rng = random.Random(seed)
    chosen = [e for e in edges if e.q <= FDR]
    for method in sorted({e.method for e in edges}):
        rest = [e for e in edges if e.method == method and e.q > FDR]
        chosen += rng.sample(rest, min(control, len(rest)))
    return chosen


def grids(start: date, until: datetime) -> dict[str, list[date]]:
    """Each frequency's dates in the window after the build.

    Args:
        start: The first date of the window.
        until: The time of the reading. The window ends on the day before it.

    Returns:
        The dates, by frequency.
    """
    last = (until - timedelta(days=1)).date()
    return {f: grid(f, start, last) for f in FREQUENCIES}


def series_after(store: Store, members: Iterable[Member], start: date,
                 until: datetime) -> dict[tuple[str, str], list[float | None]]:  # fmt: skip
    """Each member's changes from ``start`` to ``until``, on each frequency it can be read at.

    Args:
        store: The store.
        members: The graph's members.
        start: The first date of the window after the build.
        until: The time of the reading, the latest data.

    Returns:
        The changes, keyed by the member's key and the frequency.
    """
    dates = grids(start, until)
    out = {}
    for m in members:
        found = events(store, m, until)
        for f in FREQUENCIES[: FREQUENCIES.index(m.frequency) + 1]:
            out[m.key, f] = changes(found, dates[f], m.transform)
    return out


def refit(edge: Edge, moved: dict[tuple[str, str], list[float | None]]) -> dict[str, Any] | None:
    """One edge's test on the window after the build, on the dates where both have a change.

    Args:
        edge: The early build's edge.
        moved: The members' changes after the build (:func:`series_after`).

    Returns:
        The refit's sign, p-value, size and dates, or None when the window has too few dates.
    """
    cause, effect = (
        moved.get((edge.source, edge.frequency)),
        moved.get((edge.target, edge.frequency)),
    )
    if cause is None or effect is None:
        return None
    both = [(x, y) for x, y in zip(cause, effect, strict=True) if x is not None and y is not None]
    if len(both) <= MIN_ROWS:
        return None
    size, _error, p = _fit(np.array([x for x, _ in both]), np.array([y for _, y in both]),
                           edge.lag)  # fmt: skip
    return {"sign": 1 if size > 0 else -1, "p": p, "size": size, "dates": len(both)}


def _shared(read: dict[str, list[float | None]], days: Sequence[date]
            ) -> tuple[dict[str, list[float | None]], list[date], list[str]]:  # fmt: skip
    """The members of one PCMCI refit, cut to the dates that they share.

    A member with no change in the first or the last :data:`EDGE_YEAR` days would cut the
    window short, so it is left out. A member with no spread is
    left out too, because PCMCI can't test it. The rest are cut from the latest first change
    to the earliest last change.

    Args:
        read: Each member's changes on the frequency's dates, None where it has none.
        days: The frequency's dates in the window.

    Returns:
        The kept members' changes on the shared dates, those dates, and the members left out.
    """
    kept, out, ends = {}, [], {}
    for key, values in read.items():
        have = [i for i, v in enumerate(values) if v is not None]
        if (not have or (days[have[0]] - days[0]).days > EDGE_YEAR
                or (days[-1] - days[have[-1]]).days > EDGE_YEAR):  # fmt: skip
            out.append(key)
            continue
        kept[key], ends[key] = values, (have[0], have[-1])
    first = max((a for a, _ in ends.values()), default=0)
    last = min((b for _, b in ends.values()), default=-1)
    cut = {k: v[first : last + 1] for k, v in kept.items()}
    dull = [k for k, v in cut.items()
            if not _spread(np.array([MISSING if x is None else x for x in v]))]  # fmt: skip
    return ({k: v for k, v in cut.items() if k not in dull}, list(days[first : last + 1]),
            sorted(out + dull))  # fmt: skip


def _run(series: dict[str, list[float | None]], jobs: int | None,
         scores: str = "none") -> dict[str, Any] | None:  # fmt: skip
    """One PCMCI run, PC1 and then MCI, over every member at once.

    Args:
        series: Each member's changes on the shared dates (:func:`_shared`).
        jobs: Worker processes for target-parallel PCMCI, or None for automatic.
        scores: How to transform each column before ParCorr, one of :data:`SCORES` (#2990).

    Returns:
        Tigramite's results, or None when fewer than two members are left or the run fails.
    """
    names = list(series)
    if len(names) < 2:  # pragma: no mutate, equivalent: Tigramite refuses one series
        return None
    data = np.array([[MISSING if v is None else v for v in series[n]] for n in names]).T
    count = pcmci_parallel.workers(len(names), jobs)
    pool = pcmci_parallel.make_pool(count) if count > 1 else contextlib.nullcontext()
    with pool as active:
        try:
            return _mci(data, names, LAGS, pool=active, scores=scores)[0]
        except ValueError:  # Tigramite: too few dates for the lags and the parents
            return None


def pcmci_after(edges: Sequence[Edge], moved: dict[tuple[str, str], list[float | None]],
                dates: dict[str, list[date]], jobs: int | None = None,
                scores: str = "none"
                ) -> tuple[dict[tuple[str, str, int, str], dict[str, Any] | None],
                           list[dict[str, Any]]]:  # fmt: skip
    """Refit the build's PCMCI edges with PCMCI on the window after the build (#2598).

    For each frequency, one run takes the members of the build's PCMCI edges at that
    frequency, left out and cut by :func:`_shared`. PC1 finds each member's parents on the
    window, and MCI tests every link from lag 1 to :data:`LAGS`, as the build does. An edge's
    refit is its partial correlation and p-value there.

    Args:
        edges: The build's edges. Only the PCMCI ones are refitted.
        moved: The members' changes after the build (:func:`series_after`).
        dates: Each frequency's dates in the window (:func:`grids`).
        jobs: Worker processes for target-parallel PCMCI, or None for automatic.
        scores: How to transform each column before ParCorr, one of :data:`SCORES` (#2990).

    Returns:
        Each PCMCI edge's refit, keyed by source, target, lag and frequency, or None when
        the run left out an end or couldn't run. Then one line per frequency on its run.
    """
    found: dict[tuple[str, str, int, str], dict[str, Any] | None] = {}
    runs = []
    mine = [e for e in edges if e.method == "pcmci"]
    frequencies = sorted({e.frequency for e in mine}, key=FREQUENCIES.index)
    bar = Progress("pcmci runs", len(frequencies))  # one run a frequency (#1120)
    for f in frequencies:
        at = [e for e in mine if e.frequency == f]
        members = sorted({k for e in at for k in (e.source, e.target)})
        read = {k: moved[k, f] for k in members if (k, f) in moved}
        series, days, _out = _shared(read, dates[f])
        names = list(series)
        print(f"pcmci {f}: {len(names)} of {len(members)} members on {len(days)} dates",
              flush=True)  # fmt: skip
        line = {"experiment": "pcmci_run", "frequency": f, "members": len(members),
                "kept": len(names), "left_out": len(members) - len(names), "dates": len(days),
                "first": days[0].isoformat() if days else None,
                "last": days[-1].isoformat() if days else None, "ran": False}  # fmt: skip
        result = _run(series, jobs, scores=scores)
        line["ran"] = result is not None
        runs.append(line)
        bar.step()
        index = {n: i for i, n in enumerate(names)}
        for e in at:
            i, j = index.get(e.source), index.get(e.target)
            value = (np.nan if result is None or i is None or j is None
                     else float(result["val_matrix"][i, j, e.lag]))  # fmt: skip
            found[e.source, e.target, e.lag, f] = (None if np.isnan(value) else {
                "sign": _sign_of(value), "p": float(result["p_matrix"][i, j, e.lag]),
                "size": value, "dates": len(days)})  # fmt: skip
    return found, runs


def rates(rows: Sequence[tuple[Edge, dict[str, Any]]]) -> dict[str, Any]:
    """The share of edges that keep their sign, replicate, and are significant either way.

    Args:
        rows: Each edge with its refit.

    Returns:
        The counts, the rates, and the median ratio of the refit's size to the build's.
    """
    n = len(rows)
    same = sum(r["sign"] == e.sign for e, r in rows)
    rep = sum(r["sign"] == e.sign and r["p"] < ALPHA for e, r in rows)
    sig = sum(r["p"] < ALPHA for _, r in rows)
    ratios = [r["size"] / e.size for e, r in rows if e.method == "granger" and e.size != 0]
    return {
        "n": n,
        "same_sign": same,
        "replicated": rep,
        "significant": sig,
        "same_sign_rate": round(same / n, 4) if n else None,
        "replicated_rate": round(rep / n, 4) if n else None,
        "significant_rate": round(sig / n, 4) if n else None,
        "median_size_ratio": round(statistics.median(ratios), 4) if ratios else None,
    }


def kind(edge: Edge) -> str:
    """The datasets at the two ends of an edge, such as "yahoo-finance -> fred".

    Args:
        edge: The edge.

    Returns:
        The source's dataset, an arrow, and the target's dataset.
    """
    return f"{edge.source.split('/')[0]} -> {edge.target.split('/')[0]}"


def _usable_lines(method: str, done: Sequence[tuple[Edge, dict[str, Any]]],
                  tradable: set[str]) -> list[dict[str, Any]]:  # fmt: skip
    """The lines on one method's usable edges: by kind, by frequency, and onto tradables.

    Args:
        method: The method.
        done: Each refit edge with its refit.
        tradable: The member keys of tradable tickers.

    Returns:
        One line per kind and frequency, then one for the edges onto tradable tickers.
    """
    usable = [(e, r) for e, r in done if e.method == method and e.usable]
    lines = [{"experiment": "usable_kind", "method": method, "kind": name,
              **rates([(e, r) for e, r in usable if kind(e) == name])}
             for name in sorted({kind(e) for e, _ in usable})]  # fmt: skip
    lines += [{"experiment": "usable_frequency", "method": method, "frequency": name,
               **rates([(e, r) for e, r in usable if e.frequency == name])}
              for name in sorted({e.frequency for e, _ in usable})]  # fmt: skip
    trade = [(e, r) for e, r in usable if e.target in tradable]
    return [*lines, {"experiment": "usable_tradable", "method": method, **rates(trade)}]


def persistence(method: str, mine: Sequence[Edge], latest: Sequence[Edge]) -> dict[str, Any]:
    """How many of the early build's usable edges the latest build tests, keeps and uses.

    Args:
        method: The method.
        mine: The early build's edges of the method.
        latest: The latest build's edges.

    Returns:
        The ``persistence`` line.
    """
    now = {(e.source, e.target, e.lag): e for e in latest if e.method == method}
    early = [e for e in mine if e.usable]
    found = [now.get((e.source, e.target, e.lag)) for e in early]
    return {"experiment": "persistence", "method": method, "usable_then": len(early),
            "tested_now": sum(f is not None for f in found),
            "usable_now": sum(f is not None and f.usable for f in found),
            "same_sign_now": sum(f is not None and f.sign == e.sign
                                 for e, f in zip(early, found, strict=True)),
            "usable_latest": sum(e.usable for e in now.values())}  # fmt: skip


def summarise(edges: Sequence[Edge], tested: Sequence[tuple[Edge, dict[str, Any] | None]],
              as_of: datetime, until: datetime, tradable: set[str],
              latest: Sequence[Edge] | None) -> list[dict[str, Any]]:  # fmt: skip
    """The results' lines.

    Args:
        edges: Every edge of the early build.
        tested: Each refit edge, with its refit or None when the window had too few dates.
        as_of: The early build's time.
        until: The time of the reading.
        tradable: The member keys of tradable tickers.
        latest: The edges of the latest build, or None when it wasn't given.

    Returns:
        One line per experiment and group.
    """
    done = [(e, r) for e, r in tested if r is not None]
    lines: list[dict[str, Any]] = []
    for method in sorted({e.method for e in edges}):
        mine = [e for e in edges if e.method == method]
        skipped = Counter(group(e) for e, r in tested if e.method == method and r is None)
        lines.append({"experiment": "build", "method": method, "as_of": as_of.isoformat(),
                      "until": until.isoformat(), "edges": len(mine),
                      "discoveries": sum(e.q <= FDR for e in mine),
                      "usable": sum(e.usable for e in mine),
                      "members": len({e.source for e in mine} | {e.target for e in mine}),
                      "refit_skipped": dict(sorted(skipped.items()))})  # fmt: skip
        lines += [{"experiment": "replication", "method": method, "group": name,
                   **rates([(e, r) for e, r in done if e.method == method
                            and group(e) == name])} for name in GROUPS]  # fmt: skip
        lines += [{"experiment": "q_bin", "method": method, "low": low, "high": high,
                   **rates([(e, r) for e, r in done if e.method == method
                            and (low < e.q <= high or (low == 0.0 and e.q == 0.0))])}
                  for low, high in BINS]  # fmt: skip
        lines += [{"experiment": "frequency_group", "method": method, "frequency": f,
                   "group": name, **rates([(e, r) for e, r in done if e.method == method
                                           and e.frequency == f and group(e) == name])}
                  for f in sorted({e.frequency for e in mine}, key=FREQUENCIES.index)
                  for name in GROUPS]  # fmt: skip
        lines += _usable_lines(method, done, tradable)
        if latest is not None:
            lines.append(persistence(method, mine, latest))
    return lines


def _parser() -> argparse.ArgumentParser:
    """The command line's options.

    Returns:
        The parser.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--store",
        type=Path,
        required=True,
        help="the staging store with the early build and the members' data",
    )
    parser.add_argument("--as-of", required=True, help="the early build's time, ISO 8601")
    parser.add_argument(
        "--until", default=None, help="the time of the reading, ISO 8601: by default now"
    )
    parser.add_argument(
        "--latest",
        type=Path,
        default=None,
        help="graphs/all.jsonl from the Volume, for the latest build",
    )
    parser.add_argument(
        "--refit",
        choices=REFITS,
        default=REFITS[0],
        help="bivariate: each edge's own regression; pcmci: the build's PCMCI edges, with PCMCI",
    )
    parser.add_argument(
        "--pcmci-scores",
        choices=SCORES,
        default="none",
        help="transform each series' changes before PCMCI: none, normal or winsorized",
    )
    parser.add_argument("--out", type=Path, default=PAPER / "results.jsonl")
    return parser  # fmt: skip


def main(argv: Sequence[str] | None = None) -> None:
    """Refit the early build's edges after it, and write the paper's results.

    Args:
        argv: The arguments, or None for the command line's.

    Raises:
        SystemExit: The store has no build of the graph as of ``--as-of``.
    """
    args = _parser().parse_args(argv)
    stages = Stages(4)
    as_of = datetime.fromisoformat(args.as_of)
    until = datetime.fromisoformat(args.until) if args.until else datetime.now(UTC)
    store = Store(args.store)
    stages.next("Reading the early build")
    at, edges = store.graph(NAME, as_of)
    if at is None:
        raise SystemExit(f"no build of {NAME} as of {as_of.isoformat()} in {args.store}")
    registry = units.load()
    stages.next("Reading the members' changes after the build")
    moved = series_after(store, graph(registry).members, as_of.date(), until)
    runs: list[dict[str, Any]] = []
    chosen = pick(edges, CONTROL, SEED)  # both refits draw the same control (#2598)
    if args.refit == "pcmci":
        edges = [e for e in edges if e.method == "pcmci"]
        chosen = [e for e in chosen if e.method == "pcmci"]
    stages.next(f"Refitting {len(chosen)} edges ({args.refit})")
    if args.refit == "pcmci":
        found, runs = pcmci_after(edges, moved, grids(as_of.date(), until),
                                  scores=args.pcmci_scores)  # fmt: skip
        tested = [(e, found[e.source, e.target, e.lag, e.frequency]) for e in chosen]
    else:
        bar = Progress("edges refit", len(chosen))  # (#1120)
        tested = [(edge, refit(edge, moved)) for edge in chosen if not bar.step()]
    latest = None
    if args.latest is not None:
        stages.next("Reading the latest build")
        rows = [json.loads(line) for line in args.latest.read_text().splitlines()]
        top = max(r["as_of"] for r in rows)
        latest = [Edge.from_dict(r) for r in rows if r["as_of"] == top]
    lines = summarise(edges, tested, at, until, tradable_keys(registry), latest) + runs
    head = {"build": at.date().isoformat(), "refit": args.refit, "until": until.isoformat()}
    if args.pcmci_scores != "none":
        head["scores"] = args.pcmci_scores
    lines = [{**head, **line} for line in lines]  # "until" tells two windows apart (#2726)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    print(f"wrote {len(lines)} lines to {args.out}")


if __name__ == "__main__":
    main()
