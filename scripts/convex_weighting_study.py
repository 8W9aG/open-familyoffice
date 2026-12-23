"""Compare the ways to weigh a portfolio's strategies, out of sample and after costs (#3784).

Each portfolio's committed record in ``backtests/portfolios/`` holds the net returns of
each of its strategies alone, and the bill rate. The study weighs those strategies again by
each rule, from the returns before each day only. A move of money between strategies pays a
cost. Portfolios with the same strategies count once.

It writes ``docs/analyses/convex-weighting.jsonl``, which holds only measures of the books.
It takes about three minutes on 18 processes::

    uv run python scripts/convex_weighting_study.py --jobs 18
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import partial
from itertools import groupby
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # one BLAS thread a process, set before numpy loads

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from convex_weighting_model import (  # noqa: E402
    COST,
    YEAR,
    Book,
    convex,
    first_day,
    follow,
    measured,
    moving,
    once,
    read_books,
    rules,
    slack,
)
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import portfolio_weights as pw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "backtests" / "portfolios"
OUT = ROOT / "docs" / "analyses" / "convex-weighting.jsonl"
COSTS = (0.0005, COST, 0.0025)  # the cost of a trade, as a share of the money moved
FACTORS = (0.25, 1.0, 4.0)  # the sensitivity runs' factors on the convex rules' cost
MEASURES = ("sharpe", "volatility", "drawdown", "turnover", "cost")


def study(book: Book) -> list[dict[str, Any]]:
    """Every run on one book.

    Args:
        book: The book.

    Returns:
        One line a run, or none when the book has no day to start on.
    """
    moves = moving(book.excess)
    start = first_day(moves)
    if start is None:
        return []
    monthly = np.array([i == 0 or d[:7] != book.days[i - 1][:7] for i, d in enumerate(book.days)])
    daily = np.full(len(book.days), True)
    years = (np.datetime64(book.days[-1]) - np.datetime64(book.days[start])).astype(int) / YEAR
    head = {"portfolio": book.id, "strategies": book.excess.shape[1], "start": book.days[start],
            "end": book.days[-1]}  # fmt: skip
    fit, spread_of = once(pw.shrunk_min_variance_weights), once(pw.ledoit_wolf_cc)
    lines: list[dict[str, Any]] = []
    for when, due in (("daily", daily), ("monthly", monthly)):
        run = partial(follow, book.excess, moves, due, start)
        for name, rule in rules(COST, fit, spread_of).items():
            path = run(rule)
            for cost in COSTS:  # a rule that reads the cost runs again below for the others
                if cost == COST or not name.endswith(("_cost", "_cap")):
                    lines.append({**head, "rebalance": when, "rule": name, "cost_rate": cost,
                                  "factor": 1.0, **measured(path, cost, years)})  # fmt: skip
        for cost, factor in [(c, 1.0) for c in COSTS] + [(COST, f) for f in FACTORS]:
            if (cost, factor) != (COST, 1.0):
                path = run(partial(convex, cost=cost * factor, spread_of=spread_of))
                lines.append({**head, "rebalance": when, "rule": "min_variance_cost",
                              "cost_rate": cost, "factor": factor,
                              **measured(path, cost, years)})  # fmt: skip
    lines.append({**head, "rule": "solver", **slack(book.excess, moves, start, fit, spread_of)})
    return lines


def market_of(portfolio: str) -> str:
    """The market group of a portfolio, from its id.

    Args:
        portfolio: The id.

    Returns:
        The first word of the id when it names a market, or "mixed". Kalshi's and the other
        prediction portfolios are one group.
    """
    word = portfolio.split("-")[0]
    if word in ("kalshi", "prediction"):
        return "prediction"
    markets = ("bonds", "commodities", "crypto", "equities", "football", "futures", "fx")
    return word if word in markets else "mixed"


def compared(diffs: Mapping[str, float]) -> dict[str, Any]:
    """The mean paired difference over the market groups, with its t-statistic.

    Args:
        diffs: Each portfolio's difference.

    Returns:
        The mean of the groups' means and its t, each group's mean,
        the median portfolio's difference, and the share of the portfolios with a gain.
    """
    ordered = sorted(diffs, key=market_of)
    by_market = {market: statistics.fmean(diffs[p] for p in ps)
                 for market, ps in groupby(ordered, key=market_of)}  # fmt: skip
    means = list(by_market.values())
    error = statistics.stdev(means) / math.sqrt(len(means)) if len(means) > 1 else 0.0
    mean = statistics.fmean(means)
    return {"mean": mean, "t": mean / error if error else 0.0, "by_market": by_market,
            "median": statistics.median(diffs.values()),
            "gains": sum(d > 0 for d in diffs.values()) / len(diffs)}  # fmt: skip


def summary(lines: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Each run's median measures, and its Sharpe ratio less that of each baseline.

    Args:
        lines: The lines of :func:`study`, for every book.

    Returns:
        One line for each schedule, cost, factor and rule.
    """
    runs: dict[tuple[Any, ...], dict[str, Mapping[str, Any]]] = {}
    for x in lines:
        if x["rule"] != "solver":
            key = (x["rebalance"], x["cost_rate"], x["factor"], x["rule"])
            runs.setdefault(key, {})[x["portfolio"]] = x
    out = []
    for (when, cost, factor, rule), mine in runs.items():
        line = {"summary": rule, "rebalance": when, "cost_rate": cost, "factor": factor,
                "portfolios": len(mine),
                **{m: statistics.median(x[m] for x in mine.values())
                   for m in MEASURES}}  # fmt: skip
        for base in ("equal", "inverse_volatility", "shrunk_min_variance"):
            if base != rule:
                theirs = runs[when, cost, 1.0, base]
                line[f"over_{base}"] = compared(
                    {p: x["sharpe"] - theirs[p]["sharpe"] for p, x in mine.items()})  # fmt: skip
        out.append(line)
    return out


def packed(lines: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """One line a portfolio: its runs at the main cost, and its solver check.

    The summaries hold the results of the sensitivity runs.

    Args:
        lines: The lines of :func:`study`, for every book.

    Returns:
        The lines, in the order of the portfolios. Each has its runs by schedule and by rule.
    """
    out: dict[str, dict[str, Any]] = {}
    for x in lines:
        head = {k: x[k] for k in ("portfolio", "strategies", "start", "end")}
        mine = out.setdefault(x["portfolio"], head)
        if x["rule"] == "solver":
            mine["solver"] = {k: x[k] for k in ("largest", "above_1pct")}
        elif (x["cost_rate"], x["factor"]) == (COST, 1.0):
            runs = mine.setdefault(x["rebalance"], {})
            runs[x["rule"]] = {m: x[m] for m in MEASURES}
    return list(out.values())


def rounded(value: Any) -> Any:
    """A value with each number in it at 5 significant digits.

    Args:
        value: A number, a mapping or another value.

    Returns:
        The same value, rounded.
    """
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return float(f"{value:.5g}") if isinstance(value, float) else value


def main(argv: Sequence[str] | None = None) -> None:
    """Run the study and write its lines.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--jobs", type=int, default=1, help="the number of processes")
    parser.add_argument("--records", type=Path, default=RECORDS)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    # The longest books go first, so that no process ends long after the others.
    books = sorted(read_books(args.records), key=lambda b: b.excess.size, reverse=True)
    lines: list[dict[str, Any]] = []
    bar = Progress("portfolios", len(books))
    with ProcessPoolExecutor(args.jobs) as pool:
        for done in as_completed([pool.submit(study, b) for b in books]):
            lines += done.result()
            bar.step()
    lines.sort(key=lambda x: x["portfolio"])  # stable, so each book's runs keep their order
    lines = summary(lines) + packed(lines)
    args.out.write_text("".join(json.dumps(rounded(x)) + "\n" for x in lines))
    print(f"wrote {args.out}")


if __name__ == "__main__":  # pragma: no cover
    main()
