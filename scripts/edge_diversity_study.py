"""Run the experiments of the paper on graph edges between a portfolio's holdings (#2458).

The store must hold three backdated builds of the ``all`` graph, and the series that the
graph reads. The builds are as of 2019-11-01, 2019-12-01 and 2020-01-01. The paper's Appendix
A gives the commands. The script reads each tradable ticker's daily changes as the graph does,
with ``graphs.events`` and ``graphs.changes``. It reads the changes before the builds as known
at the last build, and the changes after them as known at the latest data. It writes only
counts, rates and fitted values to ``papers/graph-edges-portfolio-diversity/results.jsonl``,
never a value of a series.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import edge_diversity_model as em  # noqa: E402
from labinacan.progress import Progress, Stages  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.graph.graph import Edge  # noqa: E402
from open_familyoffice.graph.graphs import NAME, changes, events, grid  # noqa: E402
from open_familyoffice.graph.panel import Member, members  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-portfolio-diversity"
BUILDS = ("2019-11-01", "2019-12-01", "2020-01-01")  # three monthly builds, as #967 reads them
PRE = (date(2017, 1, 1), date(2019, 12, 31))  # the window of the earlier correlation
SPLIT = date(2022, 12, 31)  # the end of the window that fits the rise in correlation
TEST = date(2023, 1, 1)  # the first day of the basket test
LEAST = {"daily": 500, "weekly": 100}  # the fewest shared dates for a correlation before
LEAST_AFTER = {"daily": 600, "weekly": 120}  # and after, over the shortest window (a half)
DRAWS = 2000  # the shuffles of the permutation test
BASKETS = 1000  # the random baskets of the weighting test
SIZE = 10  # the tickers in a basket
WINDOW = 252  # the weekdays that a weighting reads, about a year
SEED = 2458  # the seed of the shuffles and the baskets


def tradable(registry: units.Registry) -> list[Member]:
    """The graph's members that are tradable Yahoo tickers whose change is a log return.

    Args:
        registry: The registry.

    Returns:
        The members, in the registry's order.
    """
    keys = {f"{s.dataset}/{s.symbol}" for t in registry.tickers.values() if t.tradable
            for s in t.sources}  # fmt: skip
    return [
        m
        for m in members(registry)[0]
        if m.key in keys and m.source.dataset == "yahoo-finance" and m.transform == "log"
    ]


def read_builds(store: Store, keys: set[str]) -> dict[str, set[em.Key]]:
    """The usable edges between the tickers in each backdated build.

    Args:
        store: The staging store.
        keys: The tickers' member keys.

    Returns:
        Each build's usable edges, by its date.

    Raises:
        SystemExit: A build is missing from the store.
    """
    out = {}
    for day in BUILDS:
        when = datetime.fromisoformat(f"{day}T00:00:00+00:00")
        builds = store.builds(NAME, when)
        if not builds or any(at != when for at, _ in builds.values()):
            raise SystemExit(f"the store has no build of {NAME} as of {day} for each method")
        out[day] = em.keys((e for _, got in builds.values() for e in got), keys)
    return out


def returns(store: Store, chosen: Sequence[Member], as_of: datetime, first: date,
            last: date) -> dict[str, dict[str, list[float | None]]]:  # fmt: skip
    """Each ticker's daily and weekly log changes over a window, as known at ``as_of``.

    Args:
        store: The store.
        chosen: The tickers.
        as_of: The time of the reading.
        first: The window's first date.
        last: Its last date.

    Returns:
        For "daily" and "weekly", each ticker's changes on the graph's dates (``graphs.grid``).
    """
    dates = {f: grid(f, first, last) for f in ("daily", "weekly")}
    out: dict[str, dict[str, list[float | None]]] = {"daily": {}, "weekly": {}}
    bar = Progress(f"series to {last}", len(chosen))
    for m in chosen:
        found = events(store, m, as_of)
        for f in out:
            out[f][m.key] = changes(found, dates[f], m.transform)
        bar.step()
    return out


def cut(series: Mapping[str, list[float | None]], dates: Sequence[date], first: date,
        last: date) -> dict[str, list[float | None]]:  # fmt: skip
    """Each series on the dates from ``first`` to ``last``.

    Args:
        series: Each ticker's changes on ``dates``.
        dates: The dates.
        first: The first date kept.
        last: The last date kept.

    Returns:
        The changes on the kept dates.
    """
    keep = [i for i, d in enumerate(dates) if first <= d <= last]
    return {k: [v[i] for i in keep] for k, v in series.items()}


def pair_rows(before: Mapping[str, Mapping[str, list[float | None]]],
              after: Mapping[str, Mapping[str, Mapping[str, list[float | None]]]],
              ) -> list[dict[str, Any]]:  # fmt: skip
    """Each pair's correlations before the builds and in each window after them.

    Args:
        before: The daily and weekly changes before the builds.
        after: For each window after them, the daily and weekly changes.

    Returns:
        One row per pair with every correlation, or no row when one is missing.
    """
    tickers = sorted(before["daily"])
    rows = []
    bar = Progress("pair correlations", len(tickers) * (len(tickers) - 1) // 2)
    for a, b in combinations(tickers, 2):
        bar.step()
        row: dict[str, Any] = {"pair": frozenset((a, b))}
        for f in ("daily", "weekly"):
            row[f"pre_{f}"] = em.correlation(before[f][a], before[f][b], LEAST[f])
            for name, window in after.items():
                row[f"{name}_{f}"] = em.correlation(window[f][a], window[f][b], LEAST_AFTER[f])
        if all(v is not None for k, v in row.items() if k != "pair"):
            rows.append(row)
    return rows


def link_test(rows: Sequence[Mapping[str, Any]], linked: set[em.Pair], drop: set[em.Pair],
              outcome: str, label: str) -> dict[str, Any]:  # fmt: skip
    """The permutation test and the fit for one group of linked pairs and one outcome.

    Args:
        rows: The pairs (:func:`pair_rows`).
        linked: The pairs of the group.
        drop: Pairs left out of both sides, such as those linked in some builds only.
        outcome: The column after the builds, such as "after_weekly", or "gap" for the
            weekly less the daily correlation after the builds.
        label: The group's name in the results.

    Returns:
        One line of results.
    """
    kept = [r for r in rows if r["pair"] not in drop or r["pair"] in linked]
    flags = [r["pair"] in linked for r in kept]
    y = [r["after_weekly"] - r["after_daily"] if outcome == "gap" else r[outcome] for r in kept]
    pre = [r["pre_weekly"] for r in kept]
    bins = em.deciles(pre)
    fit = em.ols(y, {"pre_weekly": pre, "linked": [float(f) for f in flags]})
    test = em.permutation(y, flags, bins, DRAWS, SEED)
    mine = [v for v, f in zip(y, flags, strict=True) if f]
    rest = [v for v, f in zip(y, flags, strict=True) if not f]
    by_bin = [{"bin": b,
               "linked": _mean([v for v, f, g in zip(y, flags, bins, strict=True) if f and g == b]),
               "unlinked": _mean([v for v, f, g in zip(y, flags, bins, strict=True)
                                  if not f and g == b])} for b in range(em.DECILES)]  # fmt: skip
    return {"experiment": "links", "group": label, "outcome": outcome, "pairs": len(kept),
            "linked": len(mine), "mean_linked": _mean(mine), "mean_unlinked": _mean(rest),
            "pre_linked": _mean([p for p, f in zip(pre, flags, strict=True) if f]),
            "pre_unlinked": _mean([p for p, f in zip(pre, flags, strict=True) if not f]),
            **test, "fit": fit, "bins": by_bin}  # fmt: skip


def _mean(values: Sequence[float]) -> float | None:
    """The mean, or None for no values.

    Args:
        values: The values.

    Returns:
        The mean.
    """
    return float(np.mean(values)) if values else None


def link_lines(rows: Sequence[Mapping[str, Any]], builds: Mapping[str, set[em.Key]],
               ) -> tuple[list[dict[str, Any]], set[em.Pair]]:  # fmt: skip
    """Experiment 1: whether persistent edges add to the earlier correlation.

    Args:
        rows: The pairs.
        builds: Each backdated build's usable edges.

    Returns:
        The lines, and the pairs that a persistent edge links.
    """
    lasting = em.persistent(list(builds.values()))
    ever = set(em.pairs(set.union(*builds.values())))
    linked = set(em.pairs(lasting))
    some = ever - linked  # linked in one or two builds, not in all three
    last_only = set(em.pairs(builds[BUILDS[-1]])) - linked
    both = {p for p, n in em.pairs(lasting).items() if n == 2}
    counts = {"experiment": "edges",
              **{f"usable_{d}": len(k) for d, k in builds.items()},
              "persistent": len(lasting),
              "persistent_by_method": dict(Counter(m for *_, m in lasting)),
              "pairs_tested": len(rows), "pairs_linked": len(linked & {r["pair"] for r in rows}),
              "pairs_some_builds": len(some & {r["pair"] for r in rows}),
              "pairs_two_way": len(both & {r["pair"] for r in rows})}  # fmt: skip
    lines = [counts]
    for outcome in ("after_weekly", "half1_weekly", "half2_weekly", "gap"):
        lines.append(link_test(rows, linked, some, outcome, "persistent"))
    for method in ("granger", "pcmci"):
        mine = set(em.pairs(lasting, method))
        lines.append(link_test(rows, mine, ever - mine, "after_weekly", f"persistent_{method}"))
    lines.append(link_test(rows, both, ever - both, "after_weekly", "two_way"))
    lines.append(link_test(rows, last_only, ever - last_only, "after_weekly", "last_build_only"))
    return lines, linked


def delta_line(rows: Sequence[Mapping[str, Any]], linked: set[em.Pair],
               drop: set[em.Pair]) -> dict[str, Any]:  # fmt: skip
    """The rise in correlation for a linked pair, fitted on the first half after the builds.

    The rise is the coefficient on a link in a fit of the weekly correlation less the daily
    one, from 2020 to 2022. It is how much more a linked pair moves together over a week than
    its daily correlation says, beyond an unlinked pair. The basket test reads only this value.

    Args:
        rows: The pairs.
        linked: The pairs that a persistent edge links.
        drop: The pairs linked in some builds only, left out.

    Returns:
        The line, with ``delta`` at 0 or more.
    """
    kept = [r for r in rows if r["pair"] not in drop or r["pair"] in linked]
    y = [r["half1_weekly"] - r["half1_daily"] for r in kept]
    fit = em.ols(y, {"linked": [float(r["pair"] in linked) for r in kept]})
    return {"experiment": "delta", "fit": fit, "delta": max(0.0, fit["linked"])}


def basket_lines(daily: Mapping[str, list[float | None]], days: Sequence[date],
                 linked: set[em.Pair], delta: float) -> list[dict[str, Any]]:  # fmt: skip
    """Experiment 2: the six weightings on random baskets, from 2023 on.

    Args:
        daily: Each ticker's daily changes after the builds.
        days: Their dates.
        linked: The pairs that a persistent edge links.
        delta: The rise in correlation for a linked pair (:func:`delta_line`).

    Returns:
        A ``baskets`` line with each weighting's mean measures and each paired difference.
    """
    first = next(i for i, d in enumerate(days) if d >= TEST) - WINDOW
    full = sorted(k for k, v in daily.items() if all(x is not None for x in v[first:]))
    starts, month = [], None
    for i, d in enumerate(days):
        if d >= TEST and (d.year, d.month) != month:
            starts.append(i - first)
            month = (d.year, d.month)
    weeks = [d.isocalendar()[0] * 100 + d.isocalendar()[1] for d in days[first + starts[0] :]]
    rng = random.Random(SEED)
    results: dict[str, list[dict[str, float]]] = {}
    has_link = []
    bar = Progress("baskets", BASKETS)
    for _ in range(BASKETS):
        chosen = rng.sample(full, SIZE)
        mat = np.array([daily[k][first:] for k in chosen], float).T
        links = np.array([[a != b and frozenset((a, b)) in linked for b in chosen]
                          for a in chosen])  # fmt: skip
        has_link.append(bool(links.any()))
        for name, weigh in em.weighers(links, delta).items():
            run, turnover = em.book(mat, starts, WINDOW, weigh)
            results.setdefault(name, []).append({**em.measures(run, weeks),
                                                 "turnover": turnover})  # fmt: skip
        bar.step()
    measures = ("vol_weekly", "vol_daily", "max_dd", "a_year", "turnover")
    means = {n: {m: float(np.mean([r[m] for r in rs])) for m in measures}
             for n, rs in results.items()}  # fmt: skip
    diffs = {}
    for base in ("hrp", "minvar"):
        for other in (f"{base}_edges", f"{base}_lag"):
            for m in ("vol_weekly", "vol_daily", "max_dd", "a_year"):
                d = [b[m] - a[m] for a, b in zip(results[base], results[other], strict=True)]
                diffs[f"{other}-{base}:{m}"] = em.paired(d)
                linked_only = [x for x, h in zip(d, has_link, strict=True) if h]
                diffs[f"{other}-{base}:{m}:linked"] = em.paired(linked_only)
    return [{"experiment": "baskets", "baskets": BASKETS, "size": SIZE, "window": WINDOW,
             "universe": len(full), "rebalances": len(starts), "delta": delta,
             "with_link": sum(has_link), "start": str(days[first + starts[0]]),
             "end": str(days[-1]), "means": means, "diffs": diffs}]  # fmt: skip


def registry_line(registry: units.Registry, latest: Sequence[Edge]) -> dict[str, Any]:
    """How many of the registry's portfolios hold members whose tickers share a usable edge.

    Args:
        registry: The registry.
        latest: The edges of the Volume's latest build.

    Returns:
        The counts, and the portfolios by their weighting.
    """
    keys = {t.id: f"{t.sources[0].dataset}/{t.sources[0].symbol}"
            for t in registry.tickers.values()}  # fmt: skip
    found = em.pairs(em.keys(latest, set(keys.values())))
    linked, counted, by_weighting = 0, 0, Counter()
    for p in registry.portfolios.values():
        sets = [{keys[t] for t in registry.strategies[h.strategy].tickers if t in keys}
                for h in p.holdings if h.strategy in registry.strategies]  # fmt: skip
        counted += 1
        hit = any(frozenset((a, b)) in found for x, y in combinations(sets, 2)
                  for a in x for b in y if a != b)  # fmt: skip
        if hit:
            linked += 1
            by_weighting[p.weighting or "fixed or equal"] += 1
    return {"experiment": "registry", "portfolios": counted, "linked": linked,
            "by_weighting": dict(by_weighting), "pairs_linked_latest": len(found)}  # fmt: skip


def main() -> None:  # pragma: no cover  # long-function: the six stages, in order
    """Run each experiment and write the results."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--until", required=True, help="the latest data's time, ISO 8601")
    parser.add_argument(
        "--latest",
        type=Path,
        required=True,
        help="the Volume's graphs/all.jsonl, for the registry's portfolios",
    )
    args = parser.parse_args()
    until = datetime.fromisoformat(args.until)
    store, registry = Store(args.store), units.load()
    stages = Stages(6)  # the series and the baskets take minutes (#1120)
    stages.next("reading the backdated builds")
    chosen = tradable(registry)
    builds = read_builds(store, {m.key for m in chosen})
    stages.next("reading the series")
    at = datetime.fromisoformat(f"{BUILDS[-1]}T00:00:00+00:00")
    before = returns(store, chosen, at, PRE[0], PRE[1])
    last = (until - timedelta(days=1)).date()
    after = returns(store, chosen, until, date(2020, 1, 1), last)
    days = {f: grid(f, date(2020, 1, 1), last) for f in ("daily", "weekly")}
    windows = {"after": (date(2020, 1, 1), last), "half1": (date(2020, 1, 1), SPLIT),
               "half2": (TEST, last)}  # fmt: skip
    split = {n: {f: cut(after[f], days[f], a, b) for f in after} for n, (a, b) in windows.items()}
    stages.next("correlating each pair")
    rows = pair_rows(before, split)
    stages.next("testing the links")
    lines, linked = link_lines(rows, builds)
    ever = set(em.pairs(set.union(*builds.values())))
    lines.append(delta_line(rows, linked, ever - linked))
    stages.next("weighting the baskets")
    lines += basket_lines(after["daily"], days["daily"], linked, lines[-1]["delta"])
    stages.next("checking the registry's portfolios")
    latest = [Edge.from_dict(json.loads(x)) for x in args.latest.read_text().splitlines()]
    lines.append(registry_line(registry, latest))
    read = datetime.now(UTC).date().isoformat()
    lines.append({"experiment": "run", "builds": list(BUILDS), "until": args.until,
                  "tickers": len(chosen), "read": read})  # fmt: skip
    PAPER.mkdir(parents=True, exist_ok=True)
    out = PAPER / "results.jsonl"
    out.write_text("".join(json.dumps(x, sort_keys=True, default=str) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {out}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
