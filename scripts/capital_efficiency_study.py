"""Measure how well the return on capital's standard errors cover the truth (#30, RQ3).

The return on capital is the mean profit per period over the mean capital locked for the
positions (``metrics.capital_efficiency``). Its estimate is a ratio of two means, so its
error comes from the delta method or a bootstrap. This script runs two experiments on
synthetic markets whose true return on capital is known exactly:

- **Coverage.** For each design and record length, the share of replicates whose nominal
  95% interval covers the truth. Three standard errors give the intervals: the delta method
  with an i.i.d. variance, the delta method with a Newey–West variance, and a block bootstrap.
- **Deflation.** For the best of N trials with no edge, how often a one-sided 5% test on its
  t-statistic calls it positive. The tests are raw, deflated by the expected maximum of N
  trials as the deflated Sharpe ratio is, and with a Šidák bound.

Run it with ``uv run python scripts/capital_efficiency_study.py``. It writes
``papers/capital-efficiency/results.jsonl``, one line per cell, with every seed fixed.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from open_familyoffice.metrics import capital_efficiency, expected_max, long_run_variance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "capital-efficiency" / "results.jsonl"
SEED = 30  # the issue's number: every cell's generator starts from it
LENGTHS = (60, 250, 1000)  # the record lengths, in periods
REPLICATES = 4000  # replicates per coverage cell: a 95% interval of about ±0.7 points
DRAWS = 199  # the bootstrap's draws, as the verdict's StepM uses
LEVEL = 0.95  # the intervals' nominal coverage
Z = statistics.NormalDist()
CRITICAL = Z.inv_cdf(0.5 + LEVEL / 2)  # 1.96 for a two-sided 95% interval
ALPHA = 0.05  # the one-sided level of the deflation experiment's tests
TRIALS = (1, 10, 100)  # the family sizes of the deflation experiment
RHOS = (0.0, 0.5)  # the correlations between the trials' profits
NULL_LENGTH = 250  # the record length of the deflation experiment
LONG_NULL = 1000  # the longer record of one deflation cell, to see whether the tail shrinks
NULL_REPLICATES = 4000  # replicates per deflation cell

# The designs' parameters. Each design's docstring gives its true return on capital.
DRIFT, VOL, PHI = 0.0004, 0.01, 0.1  # futures: the notional's daily mean, s.d. and AR(1)
MARGIN = 0.1  # futures: the margin per unit of notional
EXPOSURE, EXPOSURE_SD, EXPOSURE_PHI = 0.75, 0.15, 0.98  # stocks: the gross exposure's AR(1)
LOW, HIGH = 0.2, 1.0  # stocks: the bounds on the gross exposure
# Short volatility: the groups of records by their number of crashes, as (label, low, high).
CRASH_GROUPS = (("0", 0, 0), ("1-2", 1, 2), ("3-5", 3, 5), ("6+", 6, 10**9))
SIGMA_PHI, SIGMA_SD = 0.97, 0.25  # short volatility: the log volatility's AR(1)
CARRY, NOISE, CRASH, CRASH_SIZE = 0.25, 0.5, 0.02, 10.0  # short volatility: profit per unit
MARGIN_PER_VOL = 3.0  # short volatility: the margin per unit of volatility
FLAT, EDGE = 0.3, 0.02  # prediction markets: the share of flat periods and the edge
PRICE_LOW, PRICE_HIGH = 0.1, 0.9  # prediction markets: the range of contract prices


def ar1(rng: np.random.Generator, n: int, phi: float, sd: float) -> np.ndarray:
    """A stationary AR(1) series with mean 0.

    Args:
        rng: The generator.
        n: Its length.
        phi: The autoregressive coefficient, in (-1, 1).
        sd: The series' stationary standard deviation.

    Returns:
        The series.
    """
    shocks = rng.normal(0.0, sd * math.sqrt(1 - phi**2), n)
    out = np.empty(n)
    out[0] = rng.normal(0.0, sd)
    for t in range(1, n):
        out[t] = phi * out[t - 1] + shocks[t]
    return out


def futures(rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray]:
    """A futures position: constant margin, a notional return with slight autocorrelation.

    The true return on capital is DRIFT / MARGIN.

    Args:
        rng: The generator.
        n: The record length.

    Returns:
        The profits and the capital, per period.
    """
    profit = DRIFT + ar1(rng, n, PHI, VOL)
    return profit, np.full(n, MARGIN)


def stocks(rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray]:
    """A stock portfolio whose gross exposure varies and persists, apart from its returns.

    The profit is the exposure times an i.i.d. return, so the true return on capital is
    DRIFT, whatever the exposure's mean.

    Args:
        rng: The generator.
        n: The record length.

    Returns:
        The profits and the capital, per period.
    """
    capital = np.clip(EXPOSURE + ar1(rng, n, EXPOSURE_PHI, EXPOSURE_SD), LOW, HIGH)
    return capital * rng.normal(DRIFT, VOL, n), capital


def short_vol(rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray, int]:
    """A short-volatility position: margin rises with volatility, and losses come in crashes.

    Per unit of volatility, the profit is CARRY plus noise, less CRASH_SIZE with probability
    CRASH. The margin is MARGIN_PER_VOL units of volatility. Both scale with the same
    volatility, so the true return on capital is (CARRY − CRASH·CRASH_SIZE)/MARGIN_PER_VOL.

    Args:
        rng: The generator.
        n: The record length.

    Returns:
        The profits and the capital, per period, and the number of crashes in the record.
    """
    sigma = np.exp(ar1(rng, n, SIGMA_PHI, SIGMA_SD))
    crashes = rng.random(n) < CRASH
    shock = rng.normal(0.0, NOISE, n) - CRASH_SIZE * crashes
    return sigma * (CARRY + shock), MARGIN_PER_VOL * sigma, int(crashes.sum())


def prediction(rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Prediction-market bets: the stake is the price, and some periods hold nothing.

    A held period buys one contract at a price uniform on [PRICE_LOW, PRICE_HIGH], which
    pays 1 with probability price + EDGE. The true return on capital is EDGE over the mean
    price, since flat periods add nothing to either mean's ratio.

    Args:
        rng: The generator.
        n: The record length.

    Returns:
        The profits and the capital, per period.
    """
    held = rng.random(n) >= FLAT
    price = rng.uniform(PRICE_LOW, PRICE_HIGH, n)
    wins = rng.random(n) < price + EDGE
    return np.where(held, wins - price, 0.0), np.where(held, price, 0.0)


DESIGNS: dict[str, tuple[Callable[[np.random.Generator, int], tuple], float]] = {
    "futures": (futures, DRIFT / MARGIN),
    "stocks": (stocks, DRIFT),
    "short volatility": (short_vol, (CARRY - CRASH * CRASH_SIZE) / MARGIN_PER_VOL),
    "prediction market": (prediction, EDGE / ((PRICE_LOW + PRICE_HIGH) / 2)),
}


def lags(n: int) -> int:
    """The Newey–West lags: ⌊4(n/100)^(2/9)⌋, which grows slowly with the record's length.

    Args:
        n: The record's length.
    """
    return math.floor(4 * (n / 100) ** (2 / 9))


def block(n: int) -> int:
    """The bootstrap's block length: n^(1/3), rounded, so it grows slowly with the length.

    Args:
        n: The record's length.
    """
    return max(1, round(n ** (1 / 3)))


def lrv(values: np.ndarray, lag: int) -> float:
    """The Newey–West long-run variance, as ``metrics.long_run_variance`` gives it.

    It is the same sum, with divisor n, in NumPy, because the deflation experiment needs
    it 500 million times. :func:`main` checks that the two agree.

    Args:
        values: The series.
        lag: The lags, 0 for the variance.

    Returns:
        The long-run variance.
    """
    x = values - values.mean()
    n = len(x)
    total = float(x @ x) / n
    for k in range(1, lag + 1):
        total += 2 * (1 - k / (lag + 1)) * float(x[k:] @ x[:-k]) / n
    return total


def delta_se(profit: np.ndarray, capital: np.ndarray, estimate: float, lag: int) -> float:
    """The delta method's standard error of the ratio of means.

    The ratio's error is that of the mean of πₜ − R̂·cₜ, over the mean capital.

    Args:
        profit: The profits.
        capital: The capital.
        estimate: The ratio's estimate, R̂.
        lag: The Newey–West lags, 0 for the i.i.d. variance.

    Returns:
        The standard error.
    """
    residual = profit - estimate * capital
    return math.sqrt(lrv(residual, lag) / len(residual)) / float(capital.mean())


def bootstrap_se(rng: np.random.Generator, profit: np.ndarray, capital: np.ndarray) -> float:
    """The circular block bootstrap's standard error of the ratio of means.

    It draws as ``metrics.bootstrap_se`` does: blocks of consecutive periods from uniform
    starts. A block wraps round at the end, and the draw stops at n periods. The profits and
    the capital are drawn together.

    Args:
        rng: The generator.
        profit: The profits.
        capital: The capital.

    Returns:
        The standard deviation of the ratio over the draws.
    """
    n, b = len(profit), block(len(profit))
    starts = rng.integers(0, n, (DRAWS, -(-n // b)))
    index = ((starts[:, :, None] + np.arange(b)) % n).reshape(DRAWS, -1)[:, :n]
    ratios = profit[index].mean(axis=1) / capital[index].mean(axis=1)
    return float(ratios.std(ddof=1))


def wilson(hits: int, total: int) -> list[float]:
    """The Wilson 95% interval of a share.

    Args:
        hits: The successes.
        total: The trials.

    Returns:
        The interval's low and high ends.
    """
    p, z = hits / total, Z.inv_cdf(0.975)
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return [round(centre - half, 4), round(centre + half, 4)]


def coverage(design: str, n: int) -> dict:
    """One coverage cell: every replicate's estimate and its three intervals.

    Args:
        design: A key of :data:`DESIGNS`.
        n: The record length.

    Returns:
        The cell's line of results.
    """
    draw, truth = DESIGNS[design]
    rng = np.random.default_rng([SEED, list(DESIGNS).index(design), n])
    estimates, ratio_means, by_crashes = [], [], []
    hits = {"iid": 0, "hac": 0, "bootstrap": 0}
    widths: dict[str, list[float]] = {k: [] for k in hits}
    for _ in range(REPLICATES):
        profit, capital, *crashes = draw(rng, n)
        estimate = capital_efficiency(profit.tolist(), capital.tolist())
        held = capital > 0
        ratio_means.append(float((profit[held] / capital[held]).mean()))
        ses = {"iid": delta_se(profit, capital, estimate, 0),
               "hac": delta_se(profit, capital, estimate, lags(n)),
               "bootstrap": bootstrap_se(rng, profit, capital)}  # fmt: skip
        for k, se in ses.items():
            hits[k] += abs(estimate - truth) <= CRITICAL * se
            widths[k].append(2 * CRITICAL * se)
        estimates.append(estimate)
        if crashes:  # the short-volatility design counts its crashes
            covered = abs(estimate - truth) <= CRITICAL * ses["hac"]
            by_crashes.append((crashes[0], covered, estimate > truth))
    sd = statistics.stdev(estimates)
    return {
        "experiment": "coverage", "design": design, "n": n, "replicates": REPLICATES,
        "lags": lags(n), "block": block(n), "truth": truth,
        "mean_estimate": statistics.fmean(estimates),
        "bias": statistics.fmean(estimates) - truth,
        "mean_of_ratios": statistics.fmean(ratio_means),
        "sd_estimate": sd,
        "coverage": {k: hits[k] / REPLICATES for k in hits},
        "coverage_ci": {k: wilson(hits[k], REPLICATES) for k in hits},
        "width": {k: statistics.fmean(v) for k, v in widths.items()},
        "sd_over_hac_se": sd / statistics.fmean([w / (2 * CRITICAL) for w in widths["hac"]]),
        **({"by_crashes": _by_crashes(by_crashes)} if by_crashes else {}),
    }  # fmt: skip


def _by_crashes(records: list[tuple[int, bool, bool]]) -> list[dict]:
    """The Newey–West coverage of the records in each group of :data:`CRASH_GROUPS`.

    Args:
        records: Each replicate's crash count, whether its interval covered, and whether
            its estimate was above the truth.

    Returns:
        For each group with a record: its label, its share of the replicates, its coverage,
        and the share of its misses whose estimate was above the truth.
    """
    out = []
    for label, low, high in CRASH_GROUPS:
        group = [r for r in records if low <= r[0] <= high]
        if not group:
            continue
        misses = [r for r in group if not r[1]]
        above = sum(r[2] for r in misses) / len(misses) if misses else None
        out.append({"crashes": label, "share": len(group) / len(records),
                    "coverage": sum(r[1] for r in group) / len(group),
                    "coverage_ci": wilson(sum(r[1] for r in group), len(group)),
                    "misses_above": above})  # fmt: skip
    return out


def deflation(trials: int, rho: float, n: int = NULL_LENGTH) -> dict:
    """One deflation cell: the best of ``trials`` positions with no edge.

    Each trial's profit is an i.i.d. normal common factor with weight √ρ plus its own, so
    any two trials' profits correlate at ρ. Every margin is MARGIN, and every true return on
    capital is 0. The trial with the best t-statistic is tested one-sided at :data:`ALPHA`.

    Args:
        trials: The family's size, N.
        rho: The correlation between two trials' profits.
        n: The record length.

    Returns:
        The cell's line of results.
    """
    rng = np.random.default_rng([SEED, 99, trials, round(rho * 100), n])
    raw, deflated, sidak = 0, 0, 0
    one = Z.inv_cdf(1 - ALPHA)
    bound = Z.inv_cdf((1 - ALPHA) ** (1 / trials))
    capital = np.full(n, MARGIN)
    for _ in range(NULL_REPLICATES):
        common = rng.normal(0.0, VOL, n)
        own = rng.normal(0.0, VOL, (trials, n))
        profits = math.sqrt(rho) * common + math.sqrt(1 - rho) * own
        ts = []
        for profit in profits:
            estimate = float(profit.mean()) / MARGIN
            ts.append(estimate / delta_se(profit, capital, estimate, lags(n)))
        best = max(ts)
        raw += best > one
        sidak += best > bound
        # As the DSR does: the bar is the expected best of N trials with no edge, with the
        # trials' own variance. A single trial has no such bar.
        bar = expected_max(trials, statistics.variance(ts)) if trials > 1 else 0.0
        deflated += best - bar > one
    rates = {"raw": raw, "deflated": deflated, "sidak": sidak}
    return {
        "experiment": "deflation", "trials": trials, "rho": rho, "n": n,
        "replicates": NULL_REPLICATES,
        "rate": {k: v / NULL_REPLICATES for k, v in rates.items()},
        "rate_ci": {k: wilson(v, NULL_REPLICATES) for k, v in rates.items()},
    }  # fmt: skip


def _run(cell: tuple) -> dict:
    """Run one cell, by its kind and its arguments.

    Args:
        cell: The kind, "coverage" or "deflation", then the arguments of its function.
    """
    kind, *args = cell
    return coverage(*args) if kind == "coverage" else deflation(*args)


def main() -> None:
    """Run every cell in parallel and write the results in a fixed order."""
    sample = np.random.default_rng(SEED).normal(size=500)
    for lag in (0, 6):
        if not math.isclose(lrv(sample, lag), long_run_variance(sample.tolist(), lag)):
            raise SystemExit("lrv disagrees with metrics.long_run_variance")
    cells = [("coverage", d, n) for d in DESIGNS for n in LENGTHS]
    cells += [("deflation", k, rho) for rho in RHOS for k in TRIALS]
    cells += [("deflation", max(TRIALS), 0.0, LONG_NULL)]
    with ProcessPoolExecutor() as pool:
        lines = list(pool.map(_run, cells))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    for line in lines:
        print(json.dumps(line, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
