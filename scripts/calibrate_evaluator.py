"""Calibrate the verdict on synthetic strategies with a known edge or none (#5, RQ1).

Each replicate builds a synthetic market and a family of trials. It selects the trial with
the best Sharpe ratio, and judges it with the verdict (``open_familyoffice.verdict``,
``PROTOCOL_VERSION`` 1). Where no trial has an edge, the rates of "candidate" and "paper
trade" are the evaluator's false-positive rates. Where one has, they measure its power.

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

from open_familyoffice.metrics import sharpe_ratio
from open_familyoffice.sharpe_test import bootstrap_test
from open_familyoffice.verdict import PROTOCOL_VERSION, Case, judge

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "evaluator-calibration" / "results.jsonl"
DAYS = 252  # trading days a year
MARKET_MEAN, MARKET_SD = 0.0003, 0.01  # the market's daily mean and standard deviation
ACTIVE_SD = 0.005  # the active return's daily standard deviation, about 8% a year
REPLICATES = 200  # replicates per cell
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
    """

    experiment: str
    trials: int
    years: int
    ir: float = 0.0
    multiple: float = 1.0
    tails: bool = False


CELLS = (
    *(Cell("null", n, y) for y in (3, 10) for n in (1, 10, 50)),
    *(Cell("power", 10, y, ir) for ir in (0.5, 1.0, 2.0) for y in (1, 2, 3, 5, 10)),
    *(Cell("beta", 1, y, multiple=1.5) for y in (3, 10)),
    *(Cell("tails", n, y, tails=True) for y in (3, 10) for n in (1, 10)),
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


def replicate(cell: Cell, number: int) -> dict[str, object]:
    """One replicate of a cell: a world, a family, its best trial and its verdict.

    Args:
        cell: The setting.
        number: The replicate's number, which seeds it.

    Returns:
        The verdict, whether the selected trial is the edge trial, and its DSR.
    """
    rng = random.Random(f"{cell}-{number}")
    days = cell.years * DAYS
    bench = [rng.gauss(MARKET_MEAN, MARKET_SD) for _ in range(days)]
    edge_mean = cell.ir * ACTIVE_SD / math.sqrt(DAYS)
    rows = []
    for k in range(cell.trials):
        mean = edge_mean if k == 0 else 0.0  # trial 0 holds the edge, if any
        active = _active(rng, days, mean, cell.tails)
        rows.append([cell.multiple * b + a for b, a in zip(bench, active, strict=True)])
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
    return {"verdict": result.verdict, "edge": best == 0 and cell.ir > 0,
            "dsr": result.metrics["dsr"].value, "ledoit_wolf": ledoit_wolf}  # fmt: skip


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
    return {**asdict(cell), "replicates": n, "protocol": PROTOCOL_VERSION,
            "candidate": round(candidate / n, 4), "candidate_ci": wilson(candidate, n),
            "paper_trade": round(paper / n, 4), "paper_trade_ci": wilson(paper, n),
            "found": round(found / n, 4), "found_ci": wilson(found, n),
            "edge_candidate": round(edge_candidate / n, 4),
            "ledoit_wolf_rejects": round(lw_rejected / n, 4) if lw else None,
            "median_dsr": round(statistics.median(float(o["dsr"]) for o in outcomes), 4),
            }  # fmt: skip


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
    jobs = [(cell, number) for cell in CELLS for number in range(REPLICATES)]
    with ProcessPoolExecutor() as pool:
        outcomes = list(pool.map(_run, jobs, chunksize=4))
    lines = []
    for i, cell in enumerate(CELLS):
        lines.append(summarise(cell, outcomes[i * REPLICATES : (i + 1) * REPLICATES]))
        print(json.dumps(lines[-1]), file=sys.stderr)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))


if __name__ == "__main__":
    main()
