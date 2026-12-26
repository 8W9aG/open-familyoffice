"""Runs of the weekly currency portfolio and of its diagnostic books on the harness (#4242).

``scripts/fx_positive_rules_study.py`` reads them. The unit is
``fx-weekly-positive-rules-gold-value-invvol``. Its thesis takes each weekly currency family
whose best member has a Sharpe ratio above zero in its own record. :func:`books` holds that
choice at every cut-off, and :func:`judged` gives each book the verdict that the evaluator
would give it. None of these runs is recorded, and none is a new trial.

    uv run python scripts/fx_positive_rules_lab.py --jobs 4   # fill the cache of the runs
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from multiprocessing import get_context
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import studentised_gap  # noqa: E402

from open_familyoffice import portfolios, units  # noqa: E402
from open_familyoffice.bootstrap_blocks import gap_test  # noqa: E402
from open_familyoffice.bootstrap_blocks.harness_gap import price_gap_test  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run, Settings, benchmark_runs, simulate  # noqa: E402
from open_familyoffice.evaluation.harness_checks import _versus  # noqa: E402
from open_familyoffice.evaluation.verdict import Case, judge, mean_gross  # noqa: E402
from open_familyoffice.portfolios import combined, portfolio_market  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402
from open_familyoffice.units import Holding, Portfolio  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "fx-weekly-positive-rules-gold-value-invvol"
VALUE = "gold-real-value-zscore"  # the member that the draw suggested
# The best weekly member of each currency family, from the highest recorded ratio to the lowest.
FAMILIES = (
    "gold-dollar-trend-long-dollar",
    "euro-futures-speculator-extremes-weekly",
    "fx-illiquid-minus-liquid",
    "fx-majors-tsmom",
    "jpy-follows-gold-weekly",
    "fx-havens-fed-holdings-growth",
    "fomc-week-dollar-short",
    "fx-majors-weekly-reversal",
    "eurusd-asset-manager-flow",
    "haven-fx-weekly-continuation",
)
CHOSEN, RULE = 3, 4  # the families in the portfolio, and those that its rule asks for
FIFTH = FAMILIES[CHOSEN]
SETTINGS = Settings(VENUES["ibkr-us-stocks"], "uk", seed=0)  # as backtest_portfolios.py runs it
HORIZON = "weekly"
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
LATE = "2005-05-17"  # the first day on which the gold and dollar rule holds something
SEEDS = range(1, 5)
NONE = 1e-12  # an excess return below this is a day in bills
HISTORY = 252  # the past days in the market before a yearly choice can take a family
POOL = (*FAMILIES, VALUE)
KEEP = CACHE.parent / "i4242"  # the data as the study first read it, and its runs


def books() -> dict[str, tuple[tuple[str, ...], str | None]]:
    """The books: each one's members and its weighting.

    ``top 3`` is the registered portfolio and ``top 4`` is its rule as written.
    """
    own = (*FAMILIES[:CHOSEN], VALUE)
    rule = "inverse_volatility"
    out: dict[str, tuple[tuple[str, ...], str | None]] = {
        f"top {k}": ((*FAMILIES[:k], VALUE), rule) for k in range(len(FAMILIES) + 1)
    }
    for member in own:
        out[f"without {member}"] = (tuple(m for m in own if m != member), rule)
    for family in FAMILIES[CHOSEN:]:
        out[f"with {family}"] = ((*own, family), rule)
    out["equal"] = (own, None)
    return out


def book(name: str) -> Portfolio:
    """A book as an unregistered portfolio.

    Args:
        name: Its name in :func:`books`.

    Returns:
        The portfolio.
    """
    members, weighting = books()[name]
    recorded = units.load().portfolios[UNIT]
    return replace(recorded, holdings=tuple(Holding(m, None) for m in members),
                   weighting=weighting, window=recorded.window if weighting else None)  # fmt: skip


def tickers(registry: units.Registry, name: str) -> list[str]:
    """The tickers of a book's members, which its benchmark buys and holds.

    Args:
        registry: The registry.
        name: The book.
    """
    return sorted({t for m in books()[name][0] for t in registry.strategies[m].tickers})


def record(unit: str = UNIT, *, strategy: bool = False) -> dict[str, Any]:
    """A unit's committed record.

    Args:
        unit: The unit.
        strategy: Whether it is a strategy, and not a portfolio.
    """
    folder = ROOT / "backtests" / ("" if strategy else "portfolios")
    return json.loads((folder / f"{unit}.json").read_text(encoding="utf-8"))


def matches(times: Sequence[str], returns: Sequence[float], committed: Mapping[str, Any]) -> float:
    """The largest gap between a run and its committed record, which must be only rounding.

    Args:
        times: The run's times.
        returns: Its returns.
        committed: The committed record.

    Returns:
        The gap.

    Raises:
        SystemExit: The days differ, or a day's return does.
    """
    if list(times) != [row[0] for row in committed["series"]]:
        raise SystemExit("the run's days differ from the record's")
    worst = max(abs(a - row[1]) for a, row in zip(returns, committed["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"a day differs from the record by {worst:.1e}")
    return worst


@dataclass(frozen=True)
class Lab:  # pragma: no cover (the harness and the local store)
    """The data of every family, to run books on.

    Attributes:
        registry: The registry.
        lines: Each series' stored lines.
        at: The time of the committed record's run. No run reads what came later.
    """

    registry: units.Registry
    lines: Any
    at: datetime

    def market(self, name: str) -> tuple[Market, Any]:
        """The market of a book's own tickers, as the evaluator builds it, and its data.

        Args:
            name: The book.
        """
        m, data, _ = portfolio_market(self.registry, self.lines, book(name), self.at, SETTINGS)
        return m, data

    def run(self, name: str, m: Market, data: Any) -> Run:
        """Simulate a book, net of costs.

        Args:
            name: The book.
            m: The market, which can hold more tickers than the book's.
            data: The market's data.
        """
        unit = book(name)
        targets = {h.strategy: targets_for(self.registry.strategies[h.strategy])
                   for h in unit.holdings}  # fmt: skip
        policy = combined(self.registry, unit, data, targets, SETTINGS.feed, closes=m.closes)
        return simulate(m, policy, SETTINGS.venue, SETTINGS.capital, HORIZON)


def traded(lines: Mapping[Any, Any]) -> dict[Any, Any]:
    """The series that a run reads: every one but the stock factors, which only a report reads.

    Args:
        lines: Each series' stored lines, by its source.
    """
    return {k: v for k, v in lines.items() if getattr(k, "dataset", "") != "french-library"}


def lab(keep: Path = KEEP) -> Lab:  # pragma: no cover (the local store)
    """Load every family's data.

    Args:
        keep: A folder that keeps the data as the study first read it. The shared store changes
            when another session pulls.
    """
    registry, path = units.load(), keep / "data.pkl"
    if not path.is_file():
        held = [registry.strategies[s] for s in POOL]
        keep.mkdir(parents=True, exist_ok=True)
        read = records(registry, Store(CACHE / "shared"), held)
        path.write_bytes(pickle.dumps(traded(read)))
    lines = pickle.loads(path.read_bytes())  # noqa: S301, this script wrote the file
    return Lab(registry, lines, datetime.fromisoformat(record()["run"]))


def tested(run: Run, rivals: Sequence[Run], settings: Settings, first: int = 0) -> Any:
    """The test of the check "excess after costs and tax", in seconds and not in minutes.

    ``studentised_gap.p_value`` makes the draws of the evaluator's own bootstrap and gives its
    p-value (``tests/test_studentised_gap.py``). The study checks the registered book's p-value
    against the committed record.

    Args:
        run: The book's run.
        rivals: Its benchmarks' runs.
        settings: The evaluator's settings, with the seed.
        first: The first period that the test is over.
    """

    def quick(a: Sequence[float], b: Sequence[float], block: int, *, reps: int, seed: int) -> Any:
        """``sharpe_test.bootstrap_test``, as :func:`gap_test.against` calls it.

        Args:
            a: The book's monthly excess returns.
            b: The benchmark's monthly excess returns.
            block: The block length, in months.
            reps: The number of bootstrap draws.
            seed: The random seed.
        """
        p = studentised_gap.p_value(a, b, block, reps=reps, seed=seed)
        return SimpleNamespace(p_value=p)

    with patch.object(gap_test, "bootstrap_test", quick):
        return price_gap_test(run, rivals, settings, first)


def judged(run: Run, benchmarks: Sequence[Run], gap: Any, at: datetime) -> dict[str, Any]:
    """The verdict that the evaluator gives a run, with the numbers of its checks.

    ``portfolios.judged_portfolio`` builds the same case. One trial is counted, as there.

    Args:
        run: The book's run.
        benchmarks: Its benchmarks' runs.
        gap: The test of the check "excess after costs and tax".
        at: The time of the evaluation.
    """
    excess, per_period = _versus(run, benchmarks, SETTINGS)
    n = len(run.returns)
    e = judge(Case("portfolios", UNIT, at.isoformat(), run.times[0], run.times[-1],
                   [list(run.returns)], 0, 0.0, benchmarks[0].returns, excess, True,
                   seed=SETTINGS.seed, lags=min(5, n - 1), block=min(5, n),
                   exposure=mean_gross(run.held), bills=run.bills, sharpe_gap=per_period,
                   times=run.times, gap_test=gap))  # fmt: skip
    return {"verdict": e.verdict, "checks": {c.name: c.passed for c in e.checks},
            "dsr": e.metrics["dsr"].value, "gap": gap.gap, "p": gap.p_value,
            "months": gap.months, "block": gap.block}  # fmt: skip


def slim(run: Run) -> dict[str, Any]:
    """What the measures read of a run.

    Args:
        run: The run.
    """
    return {"times": list(run.times), "returns": list(run.returns), "bills": list(run.bills),
            "drags": list(run.drags), "gross": mean_gross(run.held)}  # fmt: skip


def tasks() -> list[tuple[str, ...]]:
    """Every task: the books, the crossed benchmarks, the seeds, the late span and the members."""
    out: list[tuple[str, ...]] = [("book", name) for name in books()]
    out += [("cross", a, b) for a in ("top 3", "top 4") for b in ("top 3", "top 4")]
    out += [("seed", name, str(s)) for name in ("top 3", "top 4") for s in SEEDS]
    out += [("late", name) for name in ("top 3", "top 4", "top 10")]
    out += [("alone", member) for member in POOL]
    return out


_LAB: dict[str, Lab] = {}  # each worker inherits the lab through the fork


def job(task: tuple[str, ...]) -> tuple[tuple[str, ...], Any]:  # pragma: no cover (the lab)
    """One task of the pool.

    Args:
        task: Its kind, then its arguments.

    Returns:
        The task and its result.
    """
    on, (kind, name, *rest) = _LAB["lab"], task
    if kind == "alone":  # every member on one market, so that their days line up
        m, data = on.market("top 10")
        strategy = on.registry.strategies[name]
        unit = replace(book("equal"), holdings=(Holding(name, 1.0),))
        policy = combined(on.registry, unit, data, {name: targets_for(strategy)}, SETTINGS.feed,
                          closes=m.closes)  # fmt: skip
        return task, slim(simulate(m, policy, SETTINGS.venue, SETTINGS.capital, strategy.horizon))
    m, data = on.market("top 4" if kind == "cross" else name)
    run = on.run(name, m, data)
    basket = tickers(on.registry, rest[0] if kind == "cross" else name)
    rivals = benchmark_runs(m, basket, SETTINGS.venue, SETTINGS.capital, HORIZON)
    settings = replace(SETTINGS, seed=int(rest[0])) if kind == "seed" else SETTINGS
    first = next(i for i, t in enumerate(run.times) if kind != "late" or t[:10] >= LATE)
    gap = tested(run, rivals, settings, first)
    if kind in ("seed", "late"):
        return task, {"gap": gap.gap, "p": gap.p_value, "months": gap.months}
    out = {"judged": judged(run, rivals, gap, on.at), "held": slim(rivals[0])}
    return task, out | {"run": slim(run)}


def yearly(times: Sequence[str], excess: np.ndarray) -> np.ndarray:
    """The families that the rule takes each year, from the returns of the years before.

    On the first day of a year it takes each family whose mean return over bills is above zero
    so far. Each family needs at least :data:`HISTORY` days in the market.

    Args:
        times: The days.
        excess: The members' returns over bills.

    Returns:
        A row of flags a day. The last column, gold value, is always 1.
    """
    out = np.zeros_like(excess)
    year = [t[:4] for t in times]
    chosen = np.zeros(excess.shape[1])
    for i, y in enumerate(year):
        if i == 0 or y != year[i - 1]:
            past = excess[:i]
            days = (np.abs(past) > NONE).sum(axis=0)
            chosen = ((past.sum(axis=0) > 0) & (days >= HISTORY)).astype(float)
            chosen[-1] = 1.0
        out[i] = chosen
    return out


def chosen_yearly(on: Lab, alone: Mapping[str, Any]) -> dict[str, Any]:  # pragma: no cover
    """The evaluator's run of a book whose families are chosen again each year.

    Args:
        on: The lab.
        alone: Each member's run alone, all on the market of ``top 10``.
    """
    first = alone[VALUE]
    bills = np.array(first["bills"])
    excess = np.column_stack([np.array(alone[m]["returns"]) - bills for m in POOL])
    flags = yearly(first["times"], excess)
    by_year = {t[:4]: {m for m, f in zip(POOL, row, strict=True) if f}
               for t, row in zip(first["times"], flags, strict=True)}  # fmt: skip
    m, data = on.market("top 10")
    unit, year = book("top 10"), [""]
    targets = {s: targets_for(on.registry.strategies[s]) for s in POOL}
    policy = combined(on.registry, unit, data, targets, SETTINGS.feed, closes=m.closes)
    own = portfolios.weights

    def weights(p: Portfolio, shares: Mapping[str, Any], closes: Any) -> dict[str, float]:
        """The portfolio's weights, with a member that isn't chosen this year as in bills.

        Args:
            p: The portfolio.
            shares: Each member's target shares.
            closes: The close prices.
        """
        held = {s: book if s in by_year[year[0]] else {} for s, book in shares.items()}
        return own(p, held, closes)

    def dated(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The policy, which first notes the year.

        Args:
            now: The decision time.
            drifted: The current portfolio weights.
        """
        year[0] = now.isoformat()[:4]
        return policy(now, drifted)

    with patch.object(portfolios, "weights", weights):
        run = simulate(m, dated, SETTINGS.venue, SETTINGS.capital, HORIZON)
    basket = tickers(on.registry, "top 10")
    rivals = benchmark_runs(m, basket, SETTINGS.venue, SETTINGS.capital, HORIZON)
    gap = tested(run, rivals, SETTINGS)
    return {"judged": judged(run, rivals, gap, on.at), "held": slim(rivals[0]), "run": slim(run)}


def runs(keep: Path = KEEP, jobs: int = 4) -> dict[tuple[str, ...], Any]:  # pragma: no cover
    """Every task's result, from the cache or from several processes.

    Args:
        keep: The folder of the cache. Delete its ``runs.pkl`` to run every task again.
        jobs: The number of processes.
    """
    path = keep / "runs.pkl"
    found = pickle.loads(path.read_bytes()) if path.is_file() else {}  # noqa: S301, our file
    todo = [t for t in tasks() if t not in found]
    if todo:
        _LAB["lab"] = lab(keep)
        with get_context("fork").Pool(min(jobs, os.cpu_count() or 1)) as pool:
            for k, (task, result) in enumerate(pool.imap_unordered(job, todo), 1):
                found[task] = result
                path.write_bytes(pickle.dumps(found))  # a stopped call resumes here
                print(f"{k} of {len(todo)} tasks: {' '.join(task)}", flush=True)
    if ("yearly",) not in found:
        alone = {m: found["alone", m] for m in POOL}
        found["yearly",] = chosen_yearly(_LAB.get("lab") or lab(keep), alone)
        path.write_bytes(pickle.dumps(found))
    return {t: found[t] for t in [*tasks(), ("yearly",)]}


if __name__ == "__main__":  # pragma: no cover
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--jobs", type=int, default=4, help="the number of processes")
    runs(jobs=parser.parse_args().jobs)
