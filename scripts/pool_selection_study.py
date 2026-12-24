"""Pools of the strongest strategies, or of offsetting ones, out of sample (#2268).

The rules are in ``pool_selection_model.py``. The plan on #2268 fixed them before any run.
The study reads the records in ``backtests/`` and runs no new backtest. It chooses members on
each 1 January from 2008 to 2026. It reads only the days before, and holds them for the year.

Usage::

    uv run python scripts/pool_selection_study.py

It writes :data:`OUT`. Every figure is over the bills, after each strategy's own costs.
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Progress

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool_selection_model as model  # noqa: E402  (a script beside this one)
from reversal_screen import robust_variance  # noqa: E402  (a script beside this one)

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402
from open_familyoffice.evaluation.stats.overfitting import pbo  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import bootstrap_test  # noqa: E402
from open_familyoffice.pooling import sleeves  # noqa: E402

RECORDS = ROOT / "backtests"
OUT = ROOT / "docs" / "analyses" / "strongest-or-offsetting.json"
START = date(2002, 1, 1)  # the first day read: more than the first choice's 260 weeks.
DATES = tuple(date(y, 1, 1) for y in range(2008, 2027))
END = date(2026, 12, 14)  # the day after the last day held: most records reach it.
KS = (5, 10, 20)
K = 10  # the primary pool's size, at inverse volatility.
RULES: dict[str, Callable[[model.Past, int], list[int]]] = {
    "strongest": model.strongest, "offsetting": model.offsetting}  # fmt: skip
RANDOM_POOLS = 200
BLOCK = 8  # the bootstrap's block, in weeks.
REPS = 4999
NEAR = 0.1  # a correlation under this in size is near zero.
SPY = "volatility-managed-spy"  # its record's benchmark is SPY held.


def weeks_of(daily: np.ndarray) -> np.ndarray:
    """A daily series as whole weeks, without the odd days at its start.

    Args:
        daily: One value a day.

    Returns:
        One sum a week.
    """
    return model.weekly(daily, len(daily), len(daily) // model.WEEK)


def figures(daily: np.ndarray, use: np.ndarray | None = None) -> dict[str, float]:
    """A pool's figures over the bills.

    Args:
        daily: The pool's return over the bills, one a day.
        use: Its capital in use, one a day, or None.

    Returns:
        The Sharpe ratio a year (with Lo's factor for the autocorrelation) and its error, the
        mean and volatility a year, the maximum drawdown and the mean capital in use.
    """
    week = [float(x) for x in weeks_of(daily)]
    found, year = metrics.sharpe(week), metrics.annual(week, model.WEEKS_A_YEAR)
    out = {"sharpe": found.value * year, "se": found.se * year,
           "mean": statistics.fmean(week) * model.WEEKS_A_YEAR,
           "volatility": statistics.stdev(week) * math.sqrt(model.WEEKS_A_YEAR),
           "drawdown": metrics.max_drawdown([float(x) for x in daily])}  # fmt: skip
    return out if use is None else {**out, "use": float(use.mean())}


def deflated(daily: np.ndarray, ratios: Sequence[float], variance: float | None = None) -> float:
    """The deflated Sharpe ratio of a pool over some trials.

    Args:
        daily: The pool's return over the bills, one a day.
        ratios: Each trial's Sharpe ratio a week.
        variance: The variance of the trials' ratios, or None for that of ``ratios``.

    Returns:
        The probability that the pool's true ratio exceeds the best of the trials by luck.
    """
    week = [float(x) for x in weeks_of(daily)]
    spread = statistics.variance(ratios) if variance is None else variance
    return metrics.dsr(week, len(ratios), spread)


def spy(record: Mapping[str, Any]) -> np.ndarray:
    """SPY held, over the bills, on each day that the pools are held.

    Args:
        record: The record whose benchmark is SPY held.

    Returns:
        One return a day, 0 on a day with no period.
    """
    out = np.zeros((END - DATES[0]).days)
    for (end, _, bench), bill in zip(record["series"], record["bills"], strict=True):
        k = date.fromisoformat(end[:10]).toordinal() - DATES[0].toordinal()
        if 0 <= k < len(out):
            out[k] += bench - bill
    return out


def market_of(registry: units.Registry, strategy: str) -> str:
    """A strategy's market: that of its tickers, or "mixed" for more than one.

    Args:
        registry: The registry.
        strategy: The strategy's id.

    Returns:
        The market's name.
    """
    found = {registry.tickers[t].market for t in registry.strategies[strategy].tickers}
    return found.pop() if len(found) == 1 else "mixed"


def correlation_map(p: model.Panel, markets: Mapping[str, str]) -> dict[str, Any]:
    """How many pairs of strategies offset each other, and which do so most.

    Args:
        p: The panel.
        markets: Each strategy's market.

    Returns:
        The counts over every pair, over the pairs in which both earn, and by whether the two
        share a market. Then the pairs of earning strategies with the lowest correlations.
    """
    rho, shared = model.pairs(p)
    earns = p.excess.sum(axis=0) > 0
    names = np.array([markets[s] for s in p.ids])
    upper = np.triu(np.ones_like(rho, dtype=bool), 1) & np.isfinite(rho)
    both = upper & earns[:, None] & earns[None, :]
    same = names[:, None] == names[None, :]

    def count(mask: np.ndarray) -> dict[str, float]:
        """The pairs of one group, by the size and sign of their correlation.

        Args:
            mask: The group.

        Returns:
            The pairs, those near zero and those below it, and the median correlation.
        """
        values = rho[mask]
        error = 1.96 / np.sqrt(shared[mask])
        return {"pairs": len(values), "near zero": int((abs(values) < NEAR).sum()),
                "below": int((values <= -NEAR).sum()),
                "below by 1.96 errors": int((values < -error).sum()),
                "median": float(np.median(values)) if len(values) else math.nan,
                "median shared weeks": float(np.median(shared[mask])) if len(values) else 0.0,
                }  # fmt: skip

    order = sorted(zip(*np.nonzero(both), strict=True), key=lambda ij: rho[ij])[:10]
    return {"strategies": len(p.ids), "earning": int(earns.sum()), "all": count(upper),
            "both earn": count(both), "both earn, one market": count(both & same),
            "both earn, two markets": count(both & ~same),
            "lowest": [{"a": p.ids[i], "b": p.ids[j], "rho": float(rho[i, j]),
                        "weeks": int(shared[i, j])} for i, j in order]}  # fmt: skip


def choose(name: str, k: int) -> model.Rule:
    """The rule ``name`` for pools of ``k``.

    Args:
        name: A key of :data:`RULES`.
        k: The most members.

    Returns:
        The rule.
    """
    return lambda seen, _: RULES[name](seen, k)


def at_random(seed: int, k: int) -> model.Rule:
    """A rule that chooses ``k`` candidates at random at each date.

    Args:
        seed: The pool's seed.
        k: The most members.

    Returns:
        The rule.
    """
    return lambda seen, day: random.Random(f"{seed}-{day}").sample(
        range(len(seen.ids)), min(k, len(seen.ids)))  # fmt: skip


def comparisons(p: model.Panel, seen: Mapping[date, model.Past],
                known: Mapping[date, model.Past]) -> dict[str, model.Walk]:  # fmt: skip
    """The pools beside the trials: simpler choices, and the primary pools on other terms.

    Args:
        p: The panel.
        seen: The candidates at each date.
        known: The candidates at each date whose source was out by then.

    Returns:
        Each pool, by its name.
    """

    def every(now: model.Past, _: date) -> Sequence[int]:
        """Every candidate.

        Args:
            now: The candidates.
            _: The date, which is not read.

        Returns:
            Their columns.
        """
        return range(len(now.ids))

    out = {"best single": model.walk(p, seen, END, choose("strongest", 1)),
           "every candidate": model.walk(p, seen, END, every),
           "every candidate, published only": model.walk(p, known, END, every)}  # fmt: skip
    for r in RULES:
        rule = choose(r, K)
        out[f"{r}, cap 3"] = model.walk(p, seen, END, rule, cap=3.0)
        out[f"{r}, no move cost"] = model.walk(p, seen, END, rule, cost=0.0)
        out[f"{r}, published only"] = model.walk(p, known, END, rule)
    return out


def luck(p: model.Panel, seen: Mapping[date, model.Past],
         main: Mapping[str, model.Walk]) -> dict[str, Any]:  # fmt: skip
    """The Sharpe ratios of the random pools, and the share of them below each primary pool.

    Args:
        p: The panel.
        seen: The candidates at each date.
        main: The primary pool of each rule.

    Returns:
        The random pools' median and 5% and 95% quantiles, and each rule's share.
    """
    progress, found = Progress("random pools", RANDOM_POOLS), []
    for i in range(RANDOM_POOLS):
        found.append(figures(model.walk(p, seen, END, at_random(i, K)).returns)["sharpe"])
        progress.step()
    return {"pools": RANDOM_POOLS, "median": statistics.median(found),
            "5%": float(np.quantile(found, 0.05)), "95%": float(np.quantile(found, 0.95)),
            "below": {r: sum(x < figures(t.returns)["sharpe"] for x in found) / len(found)
                      for r, t in main.items()}}  # fmt: skip


def registry_ratios(p: model.Panel) -> list[float]:
    """Each strategy's Sharpe ratio a week over the years that the pools are held.

    Args:
        p: The panel.

    Returns:
        One ratio for each strategy with at least ``model.MIN_WEEKS`` days of returns.
    """
    days = (END - DATES[0]).days
    held = model.weekly(p.excess, len(p.excess), days // model.WEEK)
    active = (p.excess[-days:] != 0).sum(axis=0) >= model.MIN_WEEKS
    return [float(x) for x in held[:, active].mean(axis=0) / held[:, active].std(axis=0, ddof=1)]


def guards(p: model.Panel, trials: Mapping[str, model.Walk],
           main: Mapping[str, model.Walk]) -> dict[str, Any]:  # fmt: skip
    """The deflated Sharpe ratios, the PBO, and the test of one rule against the other.

    Args:
        p: The panel.
        trials: Each trial, by its name, which starts with its rule.
        main: The primary pool of each rule.

    Returns:
        The report's ``dsr``, ``pbo`` and ``gap``. The gap is offsetting less strongest, a year.
    """
    week = {n: [float(x) for x in weeks_of(t.returns)] for n, t in trials.items()}
    ratios = [metrics.sharpe(w).value for w in week.values()]
    registry = registry_ratios(p)
    robust = robust_variance(registry)
    dsr = {r: {"trials": len(ratios), "over the trials": deflated(t.returns, ratios),
               "registry": len(registry), "over the registry": deflated(t.returns, registry),
               "over the registry, robust": deflated(t.returns, registry, robust)}
           for r, t in main.items()}  # fmt: skip
    rows = {r: [w for n, w in week.items() if n.startswith(r)] for r in RULES}
    ours, theirs = (week[f"{r}-{K}-invvol"] for r in ("offsetting", "strongest"))
    gap = bootstrap_test(ours, theirs, BLOCK, reps=REPS, seed=0)
    year = math.sqrt(model.WEEKS_A_YEAR)
    return {"dsr": dsr,
            "pbo": {**{r: pbo(x).pbo for r, x in rows.items()}, "both": pbo([*week.values()]).pbo},
            "gap": {"delta": gap.delta * year, "se": gap.se * year, "p": gap.p_value},
            }  # fmt: skip


def by_year(t: model.Walk) -> dict[str, float]:
    """A pool's summed return over the bills in each year.

    Args:
        t: The pool.

    Returns:
        The sum, by year.
    """
    edges = [(d - DATES[0]).days for d in [*DATES, END]]
    return {str(d.year): float(t.returns[a:b].sum())
            for d, a, b in zip(DATES, edges[:-1], edges[1:], strict=True)}  # fmt: skip


def study(p: model.Panel, published: Mapping[str, str], markets: Mapping[str, str],
          benchmark: np.ndarray) -> dict[str, Any]:  # fmt: skip
    """Run every pool, and compare them.

    Args:
        p: The panel.
        published: The date of each strategy's source, for the strategies that name one.
        markets: Each strategy's market.
        benchmark: SPY over the bills, one value a day.

    Returns:
        The report.
    """
    seen = {d: model.past(p, d) for d in DATES}
    known = {d: model.past(p, d, lambda s, d=d: published.get(s, "9999") < d.isoformat())
             for d in DATES}  # fmt: skip
    trials = {f"{r}-{k}-{w}": model.walk(p, seen, END, choose(r, k), w)
              for r in RULES for k in KS for w in model.WEIGHTS}  # fmt: skip
    main = {r: trials[f"{r}-{K}-invvol"] for r in RULES}
    others = {n: figures(t.returns, t.use) for n, t in comparisons(p, seen, known).items()}
    chosen = {r: Counter(markets[s] for ms in t.members.values() for s in ms)
              for r, t in main.items()}  # fmt: skip
    return {"days": [DATES[0].isoformat(), END.isoformat()],
            "candidates": {d.isoformat(): len(s.ids) for d, s in seen.items()},
            "published candidates": {d.isoformat(): len(s.ids) for d, s in known.items()},
            "map": correlation_map(p, markets),
            "trials": {n: figures(t.returns, t.use) for n, t in trials.items()},
            "others": {**others, "SPY held": figures(benchmark)},
            "random": luck(p, seen, main), **guards(p, trials, main),
            "years": {r: by_year(t) for r, t in main.items()},
            "members": {r: t.members for r, t in main.items()},
            "moved": {r: t.moved for r, t in main.items()},
            "markets": {r: dict(c.most_common()) for r, c in chosen.items()}}  # fmt: skip


def dumps(report: Mapping[str, Any]) -> str:
    """The report as JSON, with one key of the report on each line.

    Args:
        report: The report.

    Returns:
        The JSON text.

    Examples:
        >>> print(dumps({"a": [1, 2], "b": {"c": 3}}), end="")
        {
        "a": [1, 2],
        "b": {"c": 3}
        }
    """
    rows = ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in report.items())
    return f"{{\n{rows}\n}}\n"


def main() -> None:
    """Read the records, run the study, write :data:`OUT` and print the main figures."""
    registry = units.load()
    ids = [s for s in sorted(registry.strategies) if not sleeves.is_control(s)]
    found, left = sleeves.load(RECORDS, ids)
    print(f"{len(found)} strategies; {len(left)} have no exposures in their records", flush=True)
    records = {s: json.loads((RECORDS / f"{s}.json").read_text()).get("out of sample")
               for s in found}  # fmt: skip
    published = {s: r["split"] for s, r in records.items() if r}
    p = model.panel(found, START, date.fromordinal(END.toordinal() - 1))
    benchmark = spy(json.loads((RECORDS / f"{SPY}.json").read_text()))
    report = study(p, published, {s: market_of(registry, s) for s in p.ids}, benchmark)
    OUT.write_text(dumps({"strategies": len(found), "left out": len(left), **report}))
    for key in ("trials", "others", "random", "dsr", "pbo", "gap"):
        print(key, json.dumps(report[key], indent=1), flush=True)


if __name__ == "__main__":
    main()
