"""Run the experiments of the paper on graph edges between strategies (#2599).

The store must hold the three backdated builds of the ``all`` graph that #2458 used, as of
2019-11-01, 2019-12-01 and 2020-01-01. The paper's Appendix A gives the commands. Each
strategy's returns come from its committed record, ``backtests/<strategy>.json``, so the
store needs no series. The script writes only counts, rates and fitted values to
``papers/graph-edges-strategy-returns/results.jsonl``, never a value of a series.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import edge_diversity_model as em  # noqa: E402
import edge_strategy_model as sm  # noqa: E402
from edge_diversity_study import (  # noqa: E402
    BUILDS,
    LEAST,
    LEAST_AFTER,
    PRE,
    SPLIT,
    TEST,
    WINDOW,
    read_builds,
    tradable,
)
from edge_diversity_study import PAPER as TICKER_PAPER  # noqa: E402
from labinacan.progress import Progress, Stages  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.portfolio_weights import (  # noqa: E402
    hrp_from_covariance,
    ledoit_wolf_cc,
    long_only_min_variance,
)
from open_familyoffice.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "graph-edges-strategy-returns"
RECORDS = ROOT / "backtests"
LAST = date(2026, 12, 4)  # the last day of the test: a Friday that each record reaches
DRAWS = 2000  # the shuffles of the permutation test
BASKETS = 1000  # the random baskets of strategies
SIZE = 5  # the strategies in a basket, near the registry's largest portfolios
NARROW = 2  # the most tickers that a strategy of the narrow group trades
SEED = 2599  # the seed of the shuffles and the baskets


def ticker_delta() -> float:
    """The rise in correlation that #2458 fitted on pairs of tickers.

    Returns:
        The ``delta`` of that paper's results.

    Raises:
        SystemExit: The results hold no fitted rise.
    """
    for line in (TICKER_PAPER / "results.jsonl").read_text().splitlines():
        found = json.loads(line)
        if found.get("experiment") == "delta":
            return float(found["delta"])
    raise SystemExit("the paper of #2458 records no delta")


def chosen(registry: units.Registry, keys: set[str]) -> dict[str, list[str]]:
    """The strategies in the study, with the graph's member keys of their tickers.

    A strategy is in the study when it trades only tickers that the graph reads as tradable,
    and its record runs from before 2017 to :data:`LAST`.

    Args:
        registry: The registry.
        keys: The tradable tickers' member keys.

    Returns:
        Each strategy's member keys, by its id.
    """
    member = {t.id: f"{t.sources[0].dataset}/{t.sources[0].symbol}"
              for t in registry.tickers.values()}  # fmt: skip
    out = {}
    for sid, unit in sorted(registry.strategies.items()):
        record = RECORDS / f"{sid}.json"
        found = [member.get(t) for t in unit.tickers]
        if not record.exists() or not found or any(k not in keys for k in found):
            continue
        head = json.loads(record.read_text())
        if head["start"][:10] <= str(PRE[0]) and head["end"][:10] >= str(LAST):
            out[sid] = sorted({k for k in found if k})
    return out


def read_returns(names: Sequence[str], days: Sequence[date]) -> dict[str, list[float | None]]:
    """Each strategy's daily log returns on the grid, from its record.

    Args:
        names: The strategies.
        days: The grid of weekdays.

    Returns:
        The returns, by strategy (:func:`edge_strategy_model.on_days`).
    """
    out = {}
    bar = Progress("records", len(names))
    for sid in names:
        series = json.loads((RECORDS / f"{sid}.json").read_text())["series"]
        out[sid] = sm.on_days(sm.daily(series), days)
        bar.step()
    return out


def window(returns: Mapping[str, list[float | None]], days: Sequence[date], first: date,
           last: date) -> dict[str, dict[str, list[float | None]]]:  # fmt: skip
    """Each strategy's daily and weekly log returns from ``first`` to ``last``.

    Args:
        returns: The daily returns on ``days``.
        days: The grid.
        first: The first day kept.
        last: The last day kept.

    Returns:
        For "daily" and "weekly", each strategy's returns.
    """
    keep = [i for i, d in enumerate(days) if first <= d <= last]
    kept = [days[i] for i in keep]
    out: dict[str, dict[str, list[float | None]]] = {"daily": {}, "weekly": {}}
    for sid, values in returns.items():
        out["daily"][sid] = [values[i] for i in keep]
        out["weekly"][sid] = sm.weekly(out["daily"][sid], kept)
    return out


def pair_rows(before: Mapping[str, Mapping[str, list[float | None]]],
              after: Mapping[str, Mapping[str, Mapping[str, list[float | None]]]],
              ) -> list[dict[str, Any]]:  # fmt: skip
    """Each pair's correlations before the builds and in each window after them.

    Args:
        before: The daily and weekly returns before the builds.
        after: For each window after them, the daily and weekly returns.

    Returns:
        One row per pair with every correlation, or no row when one is missing.
    """
    names = sorted(before["daily"])
    rows = []
    bar = Progress("pair correlations", len(names) * (len(names) - 1) // 2)
    for a, b in combinations(names, 2):
        bar.step()
        row: dict[str, Any] = {"pair": frozenset((a, b))}
        for f in ("daily", "weekly"):
            row[f"pre_{f}"] = em.correlation(before[f][a], before[f][b], LEAST[f])
            for name, part in after.items():
                row[f"{name}_{f}"] = em.correlation(part[f][a], part[f][b], LEAST_AFTER[f])
        if all(v is not None for k, v in row.items() if k != "pair"):
            rows.append(row)
    return rows


def _value(row: Mapping[str, Any], outcome: str, prefix: str = "after") -> float:
    """A row's outcome: a correlation, or the weekly less the daily one for "gap".

    Args:
        row: The pair.
        outcome: A column, or "gap".
        prefix: The window of the gap.

    Returns:
        The value.
    """
    if outcome == "gap":
        return float(row[f"{prefix}_weekly"] - row[f"{prefix}_daily"])
    return float(row[outcome])


def _mean(values: Sequence[float]) -> float | None:
    """The mean, or None for no values.

    Args:
        values: The values.

    Returns:
        The mean.
    """
    return float(np.mean(values)) if values else None


def link_test(rows: Sequence[Mapping[str, Any]], linked: set[em.Pair], drop: set[em.Pair],
              outcome: str, label: str) -> dict[str, Any]:  # fmt: skip
    """The permutation test and the fit for one group of linked pairs and one outcome.

    Args:
        rows: The pairs (:func:`pair_rows`).
        linked: The pairs of the group.
        drop: Pairs left out of both sides.
        outcome: The column after the builds, or "gap".
        label: The group's name in the results.

    Returns:
        One line of results. A group with fewer than two linked pairs has only its counts.
    """
    kept = [r for r in rows if r["pair"] not in drop]
    flags = [r["pair"] in linked for r in kept]
    if sum(flags) < 2:
        return {"experiment": "links", "group": label, "outcome": outcome, "pairs": len(kept),
                "linked": sum(flags)}  # fmt: skip
    y = [_value(r, outcome) for r in kept]
    pre = [r["pre_weekly"] for r in kept]
    bins = em.deciles(pre)
    fit = em.ols(y, {"pre_weekly": pre, "linked": [float(f) for f in flags]})
    test = em.permutation(y, flags, bins, DRAWS, SEED)
    triples = list(zip(y, flags, bins, strict=True))
    by_bin = [{"bin": b, "linked": _mean([v for v, f, g in triples if f and g == b]),
               "unlinked": _mean([v for v, f, g in triples if not f and g == b])}
              for b in range(em.DECILES)]  # fmt: skip
    return {"experiment": "links", "group": label, "outcome": outcome, "pairs": len(kept),
            "linked": sum(flags), "mean_linked": _mean([v for v, f, _ in triples if f]),
            "mean_unlinked": _mean([v for v, f, _ in triples if not f]),
            "pre_linked": _mean([p for p, f in zip(pre, flags, strict=True) if f]),
            "pre_unlinked": _mean([p for p, f in zip(pre, flags, strict=True) if not f]),
            **test, "fit": fit, "bins": by_bin}  # fmt: skip


def link_lines(rows: Sequence[Mapping[str, Any]], builds: Mapping[str, set[em.Key]],
               tickers: Mapping[str, Sequence[str]]) -> tuple[list[dict[str, Any]], set[em.Pair],
                                                              set[em.Pair]]:  # fmt: skip
    """Experiment 1: whether an edge between their tickers adds to two strategies' correlation.

    Args:
        rows: The pairs of strategies.
        builds: Each backdated build's usable edges.
        tickers: Each strategy's member keys.

    Returns:
        The lines, the pairs of strategies that a persistent edge links, and the pairs left
        out of the test: those that share a ticker, and those linked in some builds only.
    """
    lasting = em.persistent(list(builds.values()))
    linked, shared = sm.links(tickers, set(em.pairs(lasting)))
    ever, _ = sm.links(tickers, set(em.pairs(set.union(*builds.values()))))
    drop = shared | (ever - linked)
    tested = {r["pair"] for r in rows}
    narrow = {s for s, k in tickers.items() if len(k) <= NARROW}
    few = {p for p in linked if p <= narrow}
    pcmci, _ = sm.links(tickers, set(em.pairs(lasting, "pcmci")))
    counts = {"experiment": "edges", "strategies": len(tickers),
              **{f"usable_{d}": len(k) for d, k in builds.items()},
              "persistent": len(lasting), "ticker_pairs_linked": len(em.pairs(lasting)),
              "pairs_tested": len(rows), "pairs_shared": len(shared & tested),
              "pairs_linked": len((linked - shared) & tested),
              "pairs_some_builds": len((ever - linked - shared) & tested),
              "narrow_strategies": len(narrow)}  # fmt: skip
    lines: list[dict[str, Any]] = [counts]
    for outcome in ("after_weekly", "half1_weekly", "half2_weekly", "gap"):
        lines.append(link_test(rows, linked, drop, outcome, "persistent"))
    outside = {r["pair"] for r in rows if not r["pair"] <= narrow}
    lines.append(link_test(rows, few, drop | outside, "after_weekly", "narrow"))
    lines.append(link_test(rows, few, drop | outside, "gap", "narrow"))
    lines.append(link_test(rows, pcmci - shared, drop | (linked - pcmci), "after_weekly",
                           "persistent_pcmci"))  # fmt: skip
    common = shared - linked
    lines.append(link_test(rows, common, linked | (ever - linked), "after_weekly", "shared"))
    return lines, linked, drop


def delta_line(rows: Sequence[Mapping[str, Any]], linked: set[em.Pair],
               drop: set[em.Pair]) -> dict[str, Any]:  # fmt: skip
    """The rise in correlation for a linked pair of strategies, fitted from 2020 to 2022.

    As in #2458, the rise is the coefficient on a link in a fit of the weekly correlation less
    the daily one, in the first half after the builds.

    Args:
        rows: The pairs.
        linked: The pairs that a persistent edge links.
        drop: The pairs left out of the test.

    Returns:
        The line, with ``delta`` at 0 or more.
    """
    kept = [r for r in rows if r["pair"] not in drop]
    y = [_value(r, "gap", "half1") for r in kept]
    fit = em.ols(y, {"linked": [float(r["pair"] in linked) for r in kept]})
    return {"experiment": "delta", "fit": fit, "delta": max(0.0, fit["linked"])}


def weighers(linked: np.ndarray, deltas: Mapping[str, float]) -> dict[str, em.Weigher]:
    """The weightings to compare: each base, with each rise, and with one lag.

    Args:
        linked: The book's linked pairs.
        deltas: Each rise in correlation, by the name of its variant.

    Returns:
        HRP and shrunk minimum variance, each plain, with each rise, and with one lag.
    """
    out: dict[str, em.Weigher] = {
        "hrp": lambda r: hrp_from_covariance(np.cov(r, rowvar=False, ddof=1)),
        "hrp_lag": lambda r: hrp_from_covariance(em.nearest_psd(em.lagged(r))),
        "minvar": lambda r: long_only_min_variance(ledoit_wolf_cc(r)),
        "minvar_lag": lambda r: long_only_min_variance(
            em.nearest_psd(ledoit_wolf_cc(r) + em.lead(r))
        ),
    }
    for name, delta in deltas.items():
        out[f"hrp_{name}"] = _raised(hrp_from_covariance, linked, delta, sample=True)
        out[f"minvar_{name}"] = _raised(long_only_min_variance, linked, delta, sample=False)
    return out


def _raised(weigh: Callable[[np.ndarray], np.ndarray], linked: np.ndarray, delta: float,
            sample: bool) -> em.Weigher:  # fmt: skip
    """A weighting on a covariance whose linked pairs have their correlation raised.

    Args:
        weigh: The weighting of a covariance.
        linked: The linked pairs.
        delta: The rise.
        sample: True for the sample covariance (HRP), False for the shrunk one.

    Returns:
        The weighting of a window of returns.
    """

    def run(r: np.ndarray) -> np.ndarray:
        cov = np.cov(r, rowvar=False, ddof=1) if sample else ledoit_wolf_cc(r)
        return weigh(em.raised(cov, linked, delta))

    return run


def run_book(mat: np.ndarray, starts: Sequence[int], weeks: Sequence[int],
             weigh: Mapping[str, em.Weigher]) -> dict[str, dict[str, float]]:  # fmt: skip
    """Each weighting's measures on one book of strategies.

    Args:
        mat: Daily log returns, one row a day from a window before the first start.
        starts: The rows of the rebalances.
        weeks: Each day's week from the first start.
        weigh: The weightings.

    Returns:
        The measures (:func:`edge_diversity_model.measures`) and turnover, by weighting.
    """
    out = {}
    for name, w in weigh.items():
        run, turnover = em.book(mat, starts, WINDOW, w)
        out[name] = {**em.measures(run, weeks), "turnover": turnover}
    return out


def diffs(results: Mapping[str, Sequence[Mapping[str, float]]], names: Sequence[str],
          has_link: Sequence[bool]) -> dict[str, dict[str, float]]:  # fmt: skip
    """Each variant's paired difference from its base, over every book and the linked ones.

    Args:
        results: Each weighting's measures, one entry a book.
        names: The variants' names, such as "edges", without the base.
        has_link: Whether each book holds a linked pair.

    Returns:
        The summaries (:func:`edge_diversity_model.paired`), by variant, base and measure.
    """
    out = {}
    for base in ("hrp", "minvar"):
        for name in names:
            other = f"{base}_{name}"
            for m in ("vol_weekly", "vol_daily", "max_dd", "a_year", "turnover"):
                d = [b[m] - a[m] for a, b in zip(results[base], results[other], strict=True)]
                out[f"{other}-{base}:{m}"] = em.paired(d)
                mine = [x for x, h in zip(d, has_link, strict=True) if h]
                if len(mine) > 1:
                    out[f"{other}-{base}:{m}:linked"] = em.paired(mine)
    return out


def book_setup(daily: Mapping[str, list[float | None]], days: Sequence[date],
               ) -> tuple[int, list[int], list[int], list[str]]:  # fmt: skip
    """The rows and the strategies that the books read.

    Args:
        daily: Each strategy's daily returns on ``days``.
        days: The grid.

    Returns:
        The first row a book reads, the rebalances from it, each day's week from the first
        rebalance, and the strategies with a return and a spread in every window.
    """
    first = next(i for i, d in enumerate(days) if d >= TEST) - WINDOW
    starts, month = [], None
    for i, d in enumerate(days):
        if d >= TEST and (d.year, d.month) != month:
            starts.append(i - first)
            month = (d.year, d.month)
    weeks = [d.isocalendar()[0] * 100 + d.isocalendar()[1] for d in days[first + starts[0] :]]
    full = []
    for sid, values in sorted(daily.items()):
        part = values[first:]
        if all(x is not None for x in part) and sm.varied(np.array(part, float)[:, None],
                                                          starts, WINDOW):  # fmt: skip
            full.append(sid)
    return first, starts, weeks, full


def basket_line(daily: Mapping[str, list[float | None]], days: Sequence[date],
                linked: set[em.Pair], deltas: Mapping[str, float]) -> dict[str, Any]:  # fmt: skip
    """Experiment 2: the weightings on random baskets of strategies, from 2023 on.

    Args:
        daily: Each strategy's daily returns.
        days: The grid.
        linked: The pairs of strategies that a persistent edge links.
        deltas: Each rise, by variant.

    Returns:
        A ``baskets`` line with each weighting's mean measures and each paired difference.
    """
    first, starts, weeks, full = book_setup(daily, days)
    rng = random.Random(SEED)
    results: dict[str, list[dict[str, float]]] = {}
    has_link, shares = [], []
    bar = Progress("baskets", BASKETS)
    for _ in range(BASKETS):
        names = rng.sample(full, SIZE)
        mat = np.array([daily[s][first:] for s in names], float).T
        links = sm.matrix(linked, names)
        has_link.append(bool(links.any()))
        shares.append(float(links.sum() / (SIZE * (SIZE - 1))))
        for name, got in run_book(mat, starts, weeks, weighers(links, deltas)).items():
            results.setdefault(name, []).append(got)
        bar.step()
    measures = ("vol_weekly", "vol_daily", "max_dd", "a_year", "turnover")
    means = {n: {m: float(np.mean([r[m] for r in rs])) for m in measures}
             for n, rs in results.items()}  # fmt: skip
    return {"experiment": "baskets", "baskets": BASKETS, "size": SIZE, "window": WINDOW,
            "universe": len(full), "rebalances": len(starts), "deltas": dict(deltas),
            "with_link": sum(has_link), "linked_share": float(np.mean(shares)),
            "start": str(days[first + starts[0]]), "end": str(days[-1]), "means": means,
            "diffs": diffs(results, list(deltas) + ["lag"], has_link)}  # fmt: skip


def registry_lines(registry: units.Registry, daily: Mapping[str, list[float | None]],
                   days: Sequence[date], linked: set[em.Pair],
                   deltas: Mapping[str, float]) -> list[dict[str, Any]]:  # fmt: skip
    """Experiment 3: the weightings on each registered portfolio's strategies, from 2023 on.

    A portfolio counts when two or more of its strategies are in the study and have a return
    and a spread in every window. The book holds only those strategies.

    Args:
        registry: The registry.
        daily: Each strategy's daily returns.
        days: The grid.
        linked: The pairs of strategies that a persistent edge links.
        deltas: Each rise, by variant.

    Returns:
        One ``portfolio`` line for each portfolio, then one ``portfolios`` line with the
        paired differences over them.
    """
    first, starts, weeks, full = book_setup(daily, days)
    usable = set(full)
    lines: list[dict[str, Any]] = []
    results: dict[str, list[dict[str, float]]] = {}
    has_link: list[bool] = []
    for p in sorted(registry.portfolios.values(), key=lambda u: u.id):
        names = sorted({h.strategy for h in p.holdings} & usable)
        if len(names) < 2:
            continue
        mat = np.array([daily[s][first:] for s in names], float).T
        links = sm.matrix(linked, names)
        got = run_book(mat, starts, weeks, weighers(links, deltas))
        has_link.append(bool(links.any()))
        for name, measured in got.items():
            results.setdefault(name, []).append(measured)
        lines.append({"experiment": "portfolio", "portfolio": p.id,
                      "weighting": p.weighting or "fixed or equal", "held": len(p.holdings),
                      "strategies": len(names), "linked_pairs": int(links.sum() // 2),
                      "measures": got})  # fmt: skip
    lines.append({"experiment": "portfolios", "portfolios": len(lines),
                  "with_link": sum(has_link),
                  "diffs": diffs(results, list(deltas) + ["lag"], has_link)})  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover  # long-function: the stages, in order
    """Run each experiment and write the results."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True)
    args = parser.parse_args()
    store, registry = Store(args.store), units.load()
    stages = Stages(6)  # the correlations and the books take minutes (#1120)
    stages.next("reading the backdated builds")
    keys = {m.key for m in tradable(registry)}
    builds = read_builds(store, keys)
    tickers = chosen(registry, keys)
    stages.next("reading the records")
    days = [PRE[0] + timedelta(days=i) for i in range((LAST - PRE[0]).days + 1)]
    days = [d for d in days if d.weekday() <= sm.FRIDAY]
    daily = read_returns(sorted(tickers), days)
    windows = {"after": (date(2020, 1, 1), LAST), "half1": (date(2020, 1, 1), SPLIT),
               "half2": (TEST, LAST)}  # fmt: skip
    before = window(daily, days, PRE[0], PRE[1])
    split = {n: window(daily, days, a, b) for n, (a, b) in windows.items()}
    stages.next("correlating each pair")
    rows = pair_rows(before, split)
    stages.next("testing the links")
    lines, linked, drop = link_lines(rows, builds, tickers)
    lines.append(delta_line(rows, linked, drop))
    deltas = {"edges": lines[-1]["delta"], "edges_tickers": ticker_delta()}
    stages.next("weighting the baskets")
    lines.append(basket_line(daily, days, linked, deltas))
    stages.next("weighting the registry's portfolios")
    lines += registry_lines(registry, daily, days, linked, deltas)
    read = datetime.now(UTC).date().isoformat()
    lines.append({"experiment": "run", "builds": list(BUILDS), "last": str(LAST),
                  "strategies": len(tickers), "read": read})  # fmt: skip
    PAPER.mkdir(parents=True, exist_ok=True)
    out = PAPER / "results.jsonl"
    out.write_text("".join(json.dumps(x, sort_keys=True, default=str) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {out}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
