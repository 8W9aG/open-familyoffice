"""Calibrate the verdict on synthetic strategies with a known edge or none (#5, RQ1).

Each replicate builds a synthetic market and a family of trials. It selects the trial with
the best Sharpe ratio, and judges it with the verdict
(``open_familyoffice.evaluation.verdict``). Each row records the rule's ``PROTOCOL_VERSION``.
The paper's results are for version 1, and version 2 runs StepM on each trial's alpha
(#324). Where no trial has an edge, the rates of "candidate" and "paper trade" are the
evaluator's false-positive rates. Where one has, they measure its power.

The world:

- Daily returns, :data:`DAYS` a year, with no costs and no tax.
- The benchmark is buy-and-hold of a market. Its daily mean is :data:`MARKET_MEAN`, and
  its standard deviation :data:`MARKET_SD`: an annual Sharpe ratio of about 0.48.
- A trial is the benchmark plus an active return, with daily standard deviation
  :data:`ACTIVE_SD`. Its mean sets the trial's annual information ratio.

Run it with ``uv run python scripts/calibrate_evaluator.py``. It writes
``papers/evaluator-calibration/results.jsonl``, one line per cell, with every seed fixed.
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.stats.independence import above_noise, clustered
from open_familyoffice.evaluation.stats.metrics import dsr, psr, sharpe_ratio
from open_familyoffice.evaluation.stats.overfitting import pbo
from open_familyoffice.evaluation.stats.selection import stepm
from open_familyoffice.evaluation.stats.sharpe_test import bootstrap_test
from open_familyoffice.evaluation.verdict import (
    DSR_LEVEL,
    FWER,
    PROTOCOL_VERSION,
    Case,
    alphas,
    judge,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "evaluator-calibration" / "results.jsonl"
DAYS = 252  # trading days a year
MARKET_MEAN, MARKET_SD = 0.0003, 0.01  # the market's daily mean and standard deviation
ACTIVE_SD = 0.005  # the active return's daily standard deviation, about 8% a year
REPLICATES = 200  # replicates per cell of the paper's first experiments
MORE = 1000  # replicates per cell of the extensions (#307), to tell 6% from 10%
CAPITAL = 100_000.0  # the capital that the costs are charged on, in USD
TURNOVER, SPREAD, BORROW = 0.10, 0.001, 0.05  # daily turnover, quoted spread, borrowing rate
REPS, BLOCK, LAGS = 199, 5, 5  # StepM's bootstrap samples, block length and Newey-West lags


@dataclass(frozen=True)
class Cell:
    """One setting of the experiments.

    Attributes:
        experiment: "null", "power", "beta" or "tails".
        trials: The trials in the family, N.
        years: The years of daily returns, T / 252.
        ir: The edge trial's annual information ratio, 0 for none.
        multiple: The multiple of the benchmark that each trial holds (experiment "beta").
        tails: Whether the active returns have t₃ shocks and AR(1) of 0.2.
        costs: Whether each trial pays the IBKR model's costs and borrowing (#307).
        garch: Whether the market has GARCH(1,1) volatility and one 20% crash (#307).
        replicates: The replicates of the cell.
    """

    experiment: str
    trials: int
    years: int
    ir: float = 0.0
    multiple: float = 1.0
    tails: bool = False
    costs: bool = False
    garch: bool = False
    replicates: int = REPLICATES


CELLS = (
    *(Cell("null", n, y) for y in (3, 10) for n in (1, 10, 50)),
    *(Cell("power", 10, y, ir) for ir in (0.5, 1.0, 2.0) for y in (1, 2, 3, 5, 10)),
    *(Cell("beta", 1, y, multiple=1.5) for y in (3, 10)),
    *(Cell("tails", n, y, tails=True) for y in (3, 10) for n in (1, 10)),
    # The extensions (#307), each with more replicates.
    *(Cell("costs", n, y, costs=True, replicates=MORE) for y in (3, 10) for n in (1, 10)),
    *(
        Cell("costs", 10, 10, 1.0, costs=True, replicates=MORE),
        Cell("costs", 1, 10, multiple=1.5, costs=True, replicates=MORE),
    ),
    *(Cell("pbo", n, y, replicates=MORE) for y in (3, 10) for n in (10, 50)),
    *(Cell("pbo", 10, 10, ir, replicates=MORE) for ir in (1.0, 2.0)),
    *(Cell("correlated", n, y, replicates=MORE) for y in (3, 10) for n in (10, 50)),
    *(Cell("alpha", n, y, replicates=MORE) for y in (3, 10) for n in (1, 10)),
    *(Cell("alpha", 1, y, multiple=1.5, replicates=MORE) for y in (3, 10)),
    Cell("alpha", 10, 10, 1.0, replicates=MORE),
    *(Cell("garch", n, y, garch=True, replicates=MORE) for y in (3, 10) for n in (1, 10)),
)


def _active(rng: random.Random, days: int, mean: float, tails: bool) -> list[float]:
    """An active return series with the given daily mean and :data:`ACTIVE_SD`.

    Args:
        rng: The random source.
        days: The number of days.
        mean: The daily mean.
        tails: Whether the shocks are t₃, scaled to unit variance, with AR(1) of 0.2.

    Returns:
        The series.
    """
    if not tails:
        return [mean + ACTIVE_SD * rng.gauss(0, 1) for _ in range(days)]
    out, last = [], 0.0
    for _ in range(days):
        chi = sum(rng.gauss(0, 1) ** 2 for _ in range(3))
        shock = rng.gauss(0, 1) / math.sqrt(chi / 3) / math.sqrt(3)  # t₃ has variance 3
        last = 0.2 * last + math.sqrt(1 - 0.04) * shock  # keeps the variance at 1
        out.append(mean + ACTIVE_SD * last)
    return out


def _garch(rng: random.Random, days: int) -> list[float]:
    """A market with GARCH(1,1) volatility and one 20% fall on a random day (#307).

    The unconditional standard deviation is :data:`MARKET_SD`, with α = 0.08 and β = 0.90.

    Args:
        rng: The random source.
        days: The number of days.

    Returns:
        The market's daily returns.
    """
    alpha, beta = 0.08, 0.90
    omega = MARKET_SD**2 * (1 - alpha - beta)
    crash, var, last, out = rng.randrange(days), MARKET_SD**2, 0.0, []
    for day in range(days):
        var = omega + alpha * last**2 + beta * var
        last = math.sqrt(var) * rng.gauss(0, 1)
        out.append(-0.20 if day == crash else MARKET_MEAN + last)
    return out


def daily_cost(multiple: float) -> float:
    """A trial's daily cost as a share of capital, from ``costs.py``'s IBKR model (#307).

    It trades :data:`TURNOVER` of its capital each day at a quoted spread of :data:`SPREAD`.
    It borrows what it holds above its capital at :data:`BORROW` a year.

    Args:
        multiple: The multiple of the benchmark that it holds.

    Returns:
        The cost, per day.
    """
    model = VENUES["ibkr-us-stocks"]
    price = 100.0
    trade = model.charge(price, TURNOVER * CAPITAL / price, spread=price * SPREAD)
    borrow = model.carry(max(multiple - 1, 0.0) * CAPITAL, 1, BORROW)
    return (trade + borrow) / CAPITAL


def _extras(cell: Cell, rows: list[list[float]], bench: list[float], best: int,
            variance: float, number: int, candidate: bool) -> dict[str, object]:  # fmt: skip
    """The extensions' measurements of one replicate (#307).

    Args:
        cell: The setting.
        rows: The trials' returns.
        bench: The benchmark's.
        best: The selected trial.
        variance: The variance of the trials' Sharpe ratios.
        number: The replicate's number, for the seeds.
        candidate: Whether the rule made the selected trial a candidate.

    Returns:
        PBO; the effective trial counts with their DSR verdicts; or the alpha test's verdict.
    """
    if cell.experiment == "pbo":
        return {"pbo": pbo(rows, 8).pbo}
    if cell.experiment == "correlated":
        mp = above_noise(rows)
        groups = max(clustered(rows, max_k=min(10, cell.trials - 1), restarts=2,
                               seed=number)) + 1  # fmt: skip
        # The selection is among the active returns, which the shared benchmark hides.
        active = above_noise([[r - b for r, b in zip(row, bench, strict=True)] for row in rows])
        found = {}
        for name, n in (("mp", mp), ("clusters", groups), ("active", active)):
            value = dsr(rows[best], n, variance) if n >= 2 else psr(rows[best])
            found[f"n_{name}"], found[f"candidate_{name}"] = n, value >= DSR_LEVEL
        return found
    if cell.experiment == "alpha":
        # Each trial's alpha series against the benchmark, r − β̂·b, tested against zero.
        # The rule uses the same alphas since version 2 (#324).
        series = alphas(rows, bench)
        chosen = best in stepm(series, [0.0] * len(bench), FWER, BLOCK, LAGS, reps=REPS,
                               seed=number)  # fmt: skip
        return {"alpha_paper": candidate and chosen and statistics.fmean(series[best]) > 0}
    return {}


def _seed(cell: Cell) -> str:
    """A cell's seed text: the paper's own for its first cells, so they reproduce unchanged.

    Args:
        cell: The setting.

    Returns:
        The text of the cell's first six fields, as the paper seeded them, then any
        extension field that isn't at its default.
    """
    text = (f"Cell(experiment={cell.experiment!r}, trials={cell.trials!r}, "
            f"years={cell.years!r}, ir={cell.ir!r}, multiple={cell.multiple!r}, "
            f"tails={cell.tails!r})")  # fmt: skip
    extra = [f"{k}={v!r}" for k, v in (("costs", cell.costs), ("garch", cell.garch)) if v]
    return text + "".join(f", {e}" for e in extra)


def replicate(cell: Cell, number: int) -> dict[str, object]:
    """One replicate of a cell: a world, a family, its best trial and its verdict.

    Args:
        cell: The setting.
        number: The replicate's number, which seeds it.

    Returns:
        The verdict, whether the selected trial is the edge trial, and its DSR.
    """
    rng = random.Random(f"{_seed(cell)}-{number}")
    days = cell.years * DAYS
    if cell.garch:
        bench = _garch(rng, days)
    else:
        bench = [rng.gauss(MARKET_MEAN, MARKET_SD) for _ in range(days)]
    edge_mean = cell.ir * ACTIVE_SD / math.sqrt(DAYS)
    rows = []
    for k in range(cell.trials):
        mean = edge_mean if k == 0 else 0.0  # trial 0 holds the edge, if any
        active = _active(rng, days, mean, cell.tails)
        cost = daily_cost(cell.multiple) if cell.costs else 0.0
        rows.append([cell.multiple * b + a - cost for b, a in zip(bench, active, strict=True)])
    sharpes = [sharpe_ratio(r) or 0.0 for r in rows]
    best = max(range(cell.trials), key=lambda k: sharpes[k])
    excess = statistics.fmean(rows[best]) - statistics.fmean(bench)
    case = Case("strategies", "synthetic", "2026-11-28T00:00:00+00:00", "2000-01-01T00:00:00+00:00",
                "2000-01-02T00:00:00+00:00", rows, best,
                statistics.pvariance(sharpes) if cell.trials > 1 else 0.0, bench, excess,
                oracle_caught=True, block=BLOCK, lags=LAGS, seed=number, reps=REPS,
                pbo_blocks=None)  # fmt: skip
    result = judge(case)
    # The Ledoit-Wolf test of the selected trial's Sharpe ratio against the benchmark's:
    # the risk-adjusted comparison that the rule's StepM, on returns, does not make.
    ledoit_wolf = (bootstrap_test(rows[best], bench, BLOCK, reps=REPS, seed=number).p_value
                   if cell.experiment == "beta" else None)  # fmt: skip
    variance = statistics.pvariance(sharpes) if cell.trials > 1 else 0.0
    extras = _extras(cell, rows, bench, best, variance, number, result.verdict != "rejected")
    return {"verdict": result.verdict, "edge": best == 0 and cell.ir > 0,
            "dsr": result.metrics["dsr"].value, "ledoit_wolf": ledoit_wolf, **extras}  # fmt: skip


def wilson(hits: int, n: int) -> tuple[float, float]:
    """The Wilson 95% interval of a rate.

    Args:
        hits: The successes.
        n: The trials.

    Returns:
        The interval's low and high ends.
    """
    z, p = 1.959964, hits / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return round(max(centre - half, 0.0), 4), round(min(centre + half, 1.0), 4)


def summarise(cell: Cell, outcomes: list[dict[str, object]]) -> dict[str, object]:
    """One cell's rates, with their Wilson intervals.

    Args:
        cell: The setting.
        outcomes: Its replicates' outcomes.

    Returns:
        The results line.
    """
    n = len(outcomes)
    candidate = sum(o["verdict"] in ("candidate", "paper trade") for o in outcomes)
    paper = sum(o["verdict"] == "paper trade" for o in outcomes)
    found = sum(o["verdict"] == "paper trade" and o["edge"] for o in outcomes)
    # The edge trial selected and past the DSR, so the share that StepM stops shows.
    edge_candidate = sum(o["verdict"] != "rejected" and o["edge"] for o in outcomes)
    lw = [o["ledoit_wolf"] for o in outcomes if o["ledoit_wolf"] is not None]
    lw_rejected = sum(p <= 0.10 for p in lw)
    return {**asdict(cell), **_extended(outcomes), "protocol": PROTOCOL_VERSION,
            "candidate": round(candidate / n, 4), "candidate_ci": wilson(candidate, n),
            "paper_trade": round(paper / n, 4), "paper_trade_ci": wilson(paper, n),
            "found": round(found / n, 4), "found_ci": wilson(found, n),
            "edge_candidate": round(edge_candidate / n, 4),
            "ledoit_wolf_rejects": round(lw_rejected / n, 4) if lw else None,
            "median_dsr": round(statistics.median(float(o["dsr"]) for o in outcomes), 4),
            }  # fmt: skip


def _extended(outcomes: list[dict[str, object]]) -> dict[str, object]:
    """The extensions' summaries of a cell, where it measured them (#307).

    Args:
        outcomes: Its replicates' outcomes.

    Returns:
        Whichever the cell measured: PBO's quantiles and the share above 0.5, the effective
        trial counts' medians and their candidate rates, or the alpha test's paper rate.
    """
    n, out = len(outcomes), {}
    if "pbo" in outcomes[0]:
        values = sorted(float(o["pbo"]) for o in outcomes)
        deciles = statistics.quantiles(values, n=10)
        out |= {"pbo_median": round(statistics.median(values), 4),
                "pbo_p10": round(deciles[0], 4), "pbo_p90": round(deciles[-1], 4),
                "pbo_above_half": round(sum(v > 0.5 for v in values) / n, 4)}  # fmt: skip
    for name in ("mp", "clusters", "active"):
        if f"n_{name}" in outcomes[0]:
            hits = sum(bool(o[f"candidate_{name}"]) for o in outcomes)
            out[f"n_{name}_median"] = statistics.median(int(o[f"n_{name}"]) for o in outcomes)
            out[f"candidate_{name}"], out[f"candidate_{name}_ci"] = (
                round(hits / n, 4),
                wilson(hits, n),
            )
    if "alpha_paper" in outcomes[0]:
        hits = sum(bool(o["alpha_paper"]) for o in outcomes)
        out["alpha_paper"], out["alpha_paper_ci"] = round(hits / n, 4), wilson(hits, n)
    return out


def _run(job: tuple[Cell, int]) -> dict[str, object]:
    """Run one replicate, for the process pool.

    Args:
        job: The cell and the replicate's number.

    Returns:
        The replicate's outcome.
    """
    return replicate(*job)


def main() -> None:
    """Run every cell and write the results."""
    jobs = [(cell, number) for cell in CELLS for number in range(cell.replicates)]
    with ProcessPoolExecutor(max_workers=16) as pool:
        outcomes = list(pool.map(_run, jobs, chunksize=4))
    lines, start = [], 0
    for cell in CELLS:
        lines.append(summarise(cell, outcomes[start : start + cell.replicates]))
        start += cell.replicates
        print(json.dumps(lines[-1]), file=sys.stderr)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))


if __name__ == "__main__":
    main()
