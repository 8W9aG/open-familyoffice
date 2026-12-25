"""Run the experiments of the papers on the news count in a volatility-managed book (#2092, #2600).

Each pair of strategies is registered, and each strategy has one recorded backtest. This
script replays each at the time of its record, and changes only what a fill costs or the
starting capital. So no row here is a new trial. It reads the local stores that
``scripts/backtest.py`` fills.

Both papers, ``papers/news-managed-volatility/`` and ``papers/news-volatility-open-to-open/``,
are published, so their results files are frozen. This version writes both pairs to the
second paper's ``rerun.jsonl``, each row with its pair (:data:`PAIRS`). That file holds the
rerun of its addendum of 2026-12-12 (#2842), and the paper's hash does not include it.
The pair ``range`` forecasts the session's range variance, and ``hold`` the variance from one
open to the next. Rows of the experiment ``target`` compare the two pairs' strategies.

Usage::

    uv run python scripts/newsvol_experiments.py
"""

from __future__ import annotations

import json
import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.costs import cash
from open_familyoffice.evaluation.runs import Run
from open_familyoffice.evaluation.stats import metrics, sharpe_test
from open_familyoffice.evaluation.stats.bootstrap import circular_batch
from open_familyoffice.evaluation.stats.scoring import default_lags

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "news-managed-volatility" / "results.jsonl"
BASELINE, NEWS = "har-vol-managed-open", "har-news-vol-managed-open"
# Each pair's baseline and its strategy with the news count (#2600).
PAIRS = {"range": (BASELINE, NEWS),
         "hold": ("har-hold-vol-managed-open", "har-news-hold-vol-managed-open")}  # fmt: skip
SECOND = ROOT / "papers" / "news-volatility-open-to-open" / "results.jsonl"  # frozen
RERUN = SECOND.with_name("rerun.jsonl")  # both pairs' rows, after the leaked bars (#2842)
YEAR = 252  # trading days
BLOCK, REPS, SEED = 22, 10_000, 2092
TEST_REPS = 999  # the Sharpe ratio test's own samples, which are slower
STAGES = ("free", "spread", "commission", "net")  # each one adds a cost to the one before
CAPITALS = (100_000.0, 1_000_000.0, 10_000_000.0)
FLATS = (0, 1, 2, 5, 10, 20, 30, 40)  # basis points of the value traded, for each fill


def measures(returns: Sequence[float], bills: Sequence[float]) -> dict[str, float]:
    """The yearly return, volatility, ratios and the drawdown of one run.

    Args:
        returns: The daily returns.
        bills: The daily bill returns on the same days.

    Returns:
        The measures. The Sharpe and Sortino ratios are over the bills.
    """
    over = [r - b for r, b in zip(returns, bills, strict=True)]
    root = math.sqrt(YEAR)
    return {
        "total": math.prod(1 + r for r in returns) - 1,
        "a year": math.prod(1 + r for r in returns) ** (YEAR / len(returns)) - 1,
        "volatility": statistics.stdev(returns) * root,
        "sharpe": cash.excess_sharpe(returns, bills).value * root,
        "sortino": metrics.sortino(over).value * root,
        "max drawdown": -metrics.max_drawdown(returns),
    }


def paired(a: Sequence[float], b: Sequence[float], bills: Sequence[float],
           reps: int = REPS, test_reps: int = TEST_REPS) -> dict[str, Any]:  # fmt: skip
    """The difference of run ``b`` from run ``a`` on the same days, with its error.

    The mean's standard error is Newey and West's. The p-value of the Sharpe ratios is from
    Ledoit and Wolf's studentized bootstrap (:func:`sharpe_test.bootstrap_test`). The
    intervals of the Sharpe ratio and the drawdown are from a circular block bootstrap that
    draws the same days for both runs.

    Args:
        a: The baseline's daily returns.
        b: The other run's daily returns.
        bills: The daily bill returns.
        reps: The bootstrap samples of the intervals.
        test_reps: The bootstrap samples of the Sharpe ratio test.

    Returns:
        The mean difference and its error in basis points a day, t, and each interval.
    """
    xs, ys, rf = np.array(a), np.array(b), np.array(bills)
    diff = ys - xs
    n = len(diff)
    lags = default_lags(n)
    se = math.sqrt(metrics.long_run_variance(diff.tolist(), lags) / n)
    index = circular_batch(n, BLOCK, reps, random.Random(SEED))
    sharpes = _sharpes((ys - rf)[index]) - _sharpes((xs - rf)[index])
    falls = _falls(ys[index]) - _falls(xs[index])
    test = sharpe_test.bootstrap_test((ys - rf).tolist(), (xs - rf).tolist(), BLOCK,
                                      reps=test_reps, seed=SEED)  # fmt: skip
    return {
        "mean bp": float(diff.mean()) * 1e4,
        "se bp": se * 1e4,
        "t": float(diff.mean()) / se,
        "lags": lags,
        "correlation": float(np.corrcoef(xs, ys)[0, 1]),
        "sharpe": float((_sharpes((ys - rf)[None]) - _sharpes((xs - rf)[None]))[0]),
        "sharpe p": test.p_value,
        "sharpe interval": np.percentile(sharpes, [2.5, 97.5]).tolist(),
        "max drawdown": float((_falls(ys[None]) - _falls(xs[None]))[0]),
        "max drawdown interval": np.percentile(falls, [2.5, 97.5]).tolist(),
    }


def breakeven(free: Sequence[float], charged: Sequence[float], cost: float,
              reps: int = REPS) -> dict[str, Any]:  # fmt: skip
    """The flat cost at which the mean daily difference is 0, with its interval.

    The mean difference falls in a straight line with the cost, so two costs give the line.
    Each bootstrap sample draws the same days for both. A sample whose difference does not
    fall with the cost has no such cost, and it counts as infinite.

    Args:
        free: The daily differences of the two books with no costs.
        charged: The daily differences at the flat cost ``cost``.
        cost: That cost, in basis points of the value traded.
        reps: The bootstrap samples.

    Returns:
        The cost, in basis points, and its 95% interval.
    """
    zero, some = np.array(free), np.array(charged)
    index = circular_batch(len(zero), BLOCK, reps, random.Random(SEED))
    tops, falls = zero[index].mean(axis=1), (zero - some)[index].mean(axis=1)
    costs = np.full(reps, math.inf)
    np.divide(cost * tops, falls, out=costs, where=falls > 0)
    low, high = np.percentile(costs, [2.5, 97.5], method="nearest").tolist()
    return {"cost bp": float(cost * zero.mean() / (zero - some).mean()), "interval": [low, high]}


def _sharpes(rows: np.ndarray) -> np.ndarray:
    """The yearly Sharpe ratio of each row of excess returns.

    Args:
        rows: One sample a row.

    Returns:
        The ratios.
    """
    out: np.ndarray = rows.mean(axis=1) / rows.std(axis=1, ddof=1) * math.sqrt(YEAR)
    return out


def _falls(rows: np.ndarray) -> np.ndarray:
    """The maximum drawdown of each row of returns, as a number of 0 or less.

    Args:
        rows: One sample a row.

    Returns:
        The drawdowns.
    """
    wealth = np.cumprod(1 + rows, axis=1)
    peak = np.maximum(np.maximum.accumulate(wealth, axis=1), 1.0)
    out: np.ndarray = (wealth / peak - 1).min(axis=1)
    return out


def book_gap(a: Run, b: Run) -> dict[str, float]:
    """How far apart the two books are, from the weights held each day.

    Args:
        a: The baseline's run.
        b: The other run.

    Returns:
        The mean summed absolute difference of the weights, each mean gross, and the
        correlation of the two gross exposures.
    """
    gaps = [sum(abs(x.get(t, 0.0) - y.get(t, 0.0)) for t in set(x) | set(y))
            for x, y in zip(a.held, b.held, strict=True)]  # fmt: skip
    gross = [[sum(abs(w) for w in h.values()) for h in r.held] for r in (a, b)]
    return {
        "mean gap": statistics.fmean(gaps),
        "gross, baseline": statistics.fmean(gross[0]),
        "gross, news": statistics.fmean(gross[1]),
        "gross correlation": statistics.correlation(*gross),
    }


def monthly(times: Sequence[str], a: Sequence[float], b: Sequence[float]) -> list[list[Any]]:
    """The running sum of the daily differences at the end of each month, in basis points.

    Args:
        times: The end time of each period, as ISO 8601 times.
        a: The baseline's daily returns.
        b: The other run's daily returns.

    Returns:
        Each month, as YYYY-MM, with its sum so far.
    """
    total, out = 0.0, dict[str, float]()
    for time, x, y in zip(times, a, b, strict=True):
        total += (y - x) * 1e4
        out[time[:7]] = total
    return [[month, value] for month, value in out.items()]


def yearly(times: Sequence[str], a: Sequence[float], b: Sequence[float]) -> list[list[Any]]:
    """The mean daily difference in each calendar year, in basis points.

    Args:
        times: The end time of each period, as ISO 8601 times.
        a: The baseline's daily returns.
        b: The other run's daily returns.

    Returns:
        Each year, its days and its mean difference.
    """
    days: dict[str, list[float]] = {}
    for time, x, y in zip(times, a, b, strict=True):
        days.setdefault(time[:4], []).append((y - x) * 1e4)
    return [[year, len(ds), statistics.fmean(ds)] for year, ds in days.items()]


def remembered(targets: Callable[[Any, datetime], dict[str, float]]) -> Callable[..., Any]:
    """The same rule, which computes each time's shares once, because the costs don't change them.

    Args:
        targets: The strategy's ``targets(data, now)``.

    Returns:
        The function.
    """
    kept: dict[datetime, dict[str, float]] = {}

    def read(data: Any, now: datetime) -> dict[str, float]:
        """The rule's shares at ``now``, from the first time that it was asked.

        Args:
            data: The bars visible at ``now``.
            now: The decision's time.

        Returns:
            Each ticker's share.
        """
        if now not in kept:
            kept[now] = targets(data, now)
        return dict(kept[now])

    return read


def setup(stage: str, market: Any, venue: Any) -> tuple[Any, Any]:
    """The market and the venue of one cost stage.

    Args:
        stage: One of :data:`STAGES`, or "flat " and a number of basis points. A flat stage
            charges that share of each fill's value, with no spread, commission or margin.
        market: The strategy's market.
        venue: The venue's whole cost model.

    Returns:
        The market, with no spreads when the stage is "free" or flat, and the venue, with the
        fees and the margin spread that the stage charges.
    """
    share = float(stage.removeprefix("flat ")) / 1e4 if stage.startswith("flat ") else 0.0
    if stage == "free" or stage.startswith("flat "):
        market = replace(market, spreads={t: {} for t in market.spreads})
    if stage not in ("commission", "net"):
        venue = replace(venue, fee=lambda price, quantity, _maker: share * price * quantity)
    if stage != "net":
        venue = replace(venue, margin_spread=0.0)
    return market, venue


def row(name: str, stage: str, capital: float, run: Run) -> dict[str, Any]:
    """One run's row.

    Args:
        name: The strategy's id, or a comparison's name.
        stage: The cost stage.
        capital: The starting capital.
        run: The run.

    Returns:
        The row.
    """
    traded = sum(abs(t.quantity) * t.price for t in run.trades)
    return {"experiment": "run", "name": name, "stage": stage, "capital": capital,
            "periods": len(run.returns), "start": run.times[0][:10], "end": run.times[-1][:10],
            "costs": run.costs / capital, "financing": run.financing / capital,
            "turnover": run.turnover, "fills": len(run.trades),
            "mean fill": traded / len(run.trades),
            "cost bp of value traded": run.costs / traded * 1e4,
            "mean gross": statistics.fmean(sum(h.values()) for h in run.held),
            **measures(run.returns, run.bills)}  # fmt: skip


def compare(runs: Mapping[tuple[str, str, float], Run], baseline: str = BASELINE,
            news: str = NEWS) -> list[dict[str, Any]]:  # fmt: skip
    """The rows that compare the two strategies, at each stage and each capital.

    Args:
        runs: Each run, by its name, stage and capital.
        baseline: The baseline's id.
        news: The id of the strategy with the news count.

    Returns:
        The rows.
    """
    out: list[dict[str, Any]] = []
    for (name, stage, capital), a in runs.items():
        if name != baseline:
            continue
        b = runs[(news, stage, capital)]
        key = {"stage": stage, "capital": capital}
        out += [
            {"experiment": "paired", **key, **paired(a.returns, b.returns, a.bills)},
            {"experiment": "books", **key, **book_gap(a, b)},
            {"experiment": "monthly", **key, "sums": monthly(a.times, a.returns, b.returns)},
            {"experiment": "yearly", **key, "means": yearly(a.times, a.returns, b.returns)},
        ]
    return out


def across(runs: Mapping[tuple[str, str, float], Run], stage: str,
           capital: float) -> list[dict[str, Any]]:  # fmt: skip
    """The rows that compare each strategy of the pair ``hold`` with its twin of ``range``.

    Args:
        runs: Each run, by its name, stage and capital.
        stage: The cost stage.
        capital: The starting capital.

    Returns:
        One row for the baselines and one for the strategies with the news count.
    """
    out = []
    for role, old, new in zip(("baseline", "news"), PAIRS["range"], PAIRS["hold"], strict=True):
        a, b = runs[(old, stage, capital)], runs[(new, stage, capital)]
        out.append({"experiment": "target", "role": role, "stage": stage, "capital": capital,
                    **paired(a.returns, b.returns, a.bills)})  # fmt: skip
    return out


def replay(
    registry: Any, venue: Any, name: str
) -> dict[tuple[str, str, float], Run]:  # pragma: no cover
    """Replay one strategy at its record's time, at every cost stage and capital.

    Args:
        registry: The registry (``units.Registry``).
        venue: The venue's whole cost model.
        name: The strategy's id.

    Returns:
        Each run, by the strategy, the stage and the capital.

    Raises:
        SystemExit: The net replay differs from the record, so the rows would describe another
            run.
    """
    from open_familyoffice.evaluation.harness import (
        Settings,
        simulate,
        strategy_market,
        strategy_policy,
    )
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records, targets_for

    # The record's own time decides which bars the replay sees, as it did for the record.
    saved = json.loads((ROOT / "backtests" / f"{name}.json").read_text())
    unit, at = registry.strategies[name], datetime.fromisoformat(saved["run"])
    settings = Settings(venue)
    data = records(registry, Store(CACHE / name), [unit])
    whole = strategy_market(registry, data, unit, at, settings)
    rule = targets_for(unit)
    if rule is None:
        raise SystemExit(f"{name} has no rule")
    policy = strategy_policy(registry, unit, data, remembered(rule), settings.feed)
    # The rule's shares don't depend on the costs, so every stage reads them once.
    plan = [(s, CAPITALS[0]) for s in STAGES] + [("net", c) for c in CAPITALS[1:]]
    plan += [(f"flat {bp}", CAPITALS[0]) for bp in FLATS]
    runs = {}
    for stage, capital in plan:
        market, model = setup(stage, whole, venue)
        print(name, stage, capital, flush=True)
        runs[(name, stage, capital)] = simulate(market, policy, model, capital, unit.horizon)
    # The net replay must give the record's own returns, or the rows describe another run.
    net = runs[(name, "net", CAPITALS[0])].returns
    worst = max(abs(x - r[1]) for x, r in zip(net, saved["series"], strict=True))
    if worst > 1e-6:
        raise SystemExit(f"{name}: the replay differs from its record by {worst}")
    return runs


def main() -> None:  # pragma: no cover (the local stores and the harness)
    """Replay both pairs' strategies at every stage and capital, and write the rows."""
    from open_familyoffice import units
    from open_familyoffice.costs.costs import VENUES

    registry, venue = units.load(), VENUES["ibkr-us-stocks"]
    runs: dict[tuple[str, str, float], Run] = {}
    rows: list[dict[str, Any]] = []
    for pair, (baseline, news) in PAIRS.items():
        mine = {**replay(registry, venue, baseline), **replay(registry, venue, news)}
        runs.update(mine)
        found = [row(*key, run) for key, run in mine.items()] + compare(mine, baseline, news)
        gaps = [[y - x for x, y in zip(runs[(baseline, stage, CAPITALS[0])].returns,
                                       runs[(news, stage, CAPITALS[0])].returns, strict=True)]
                for stage in ("free", f"flat {FLATS[-1]}")]  # fmt: skip
        found.append({"experiment": "breakeven", **breakeven(gaps[0], gaps[1], FLATS[-1])})
        rows += [{"pair": pair, **r} for r in found]
    rows += [r for stage in ("free", "net") for r in across(runs, stage, CAPITALS[0])]
    RERUN.write_text("".join(json.dumps(r) + "\n" for r in rows))


if __name__ == "__main__":  # pragma: no cover
    main()
