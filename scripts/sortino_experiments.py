"""Run the Sortino ratio study's experiments, and record each cell (#29, RQ2).

The experiments:

- ``choices``: what the target and the divisor change, on Normal daily returns.
- ``coverage``: how often four 95% intervals cover the true ratio, by process and length.
- ``downside``: the same intervals on short monthly samples, by the count below the target.
- ``difference``: the size and power of three tests of a difference of two ratios.
- ``deflated``: how often a deflated Sortino ratio promotes the best of N trials.
- ``maxnull`` and ``real``: the follow-up of #710 (:mod:`sortino_followup`).

Run it with ``uv run python scripts/sortino_experiments.py``. It writes
``papers/sortino-inference/results.jsonl``, one line per cell. Name experiments after it to
run only those, and keep the file's other lines. Each cell's seed comes from
its settings, so a cell gives the same line on every run.
"""

from __future__ import annotations

import json
import math
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sortino_followup as followup  # noqa: E402
from sortino_inference import (  # noqa: E402
    BURN,
    DAILY,
    DF,
    MONTHLY,
    N01,
    PROCESSES,
    SD,
    Z95,
    garch_sd,
    hac_se,
    influence,
    mean_for,
    normal_ratio,
    ratios,
    shocks,
    stationary,
    wilson,
)

from open_familyoffice.evaluation.stats.metrics import dsr, expected_max  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "sortino-inference" / "results.jsonl"
REPLICATES = 1000  # replicates per cell
REPS = 399  # bootstrap draws per replicate
LEVEL = 0.95  # the deflated ratio's level for a promotion, as for the DSR
TARGET_RF = 0.04  # the risk-free target of the choices experiment, a year
METHODS = ("delta", "hac", "percentile", "boot_t")
Rng = np.random.Generator
Array = np.ndarray


@dataclass(frozen=True)
class Cell:
    """One setting of an experiment.

    Attributes:
        experiment: One of the experiments in the module's docstring.
        process: The return process, or the pair's kind for ``difference``.
        freq: The periods a year.
        n: The periods in each sample.
        ratio: The true annual Sortino ratio at target 0, or the Sharpe ratio for
            ``choices``. For ``difference`` it is the second series' ratio.
        trials: The trials, N, for ``deflated``.
        corr: The shocks' correlation: between the two series, or between the trials.
        gap: The first series' ratio less the second's, a year, for ``difference``.
    """

    experiment: str
    process: str
    freq: int
    n: int
    ratio: float
    trials: int = 1
    corr: float = 0.0
    gap: float = 0.0


def seed(cell: Cell) -> int:
    """The seed of a cell, from its settings.

    Args:
        cell: The cell.

    Returns:
        The seed.
    """
    return zlib.crc32(json.dumps(asdict(cell), sort_keys=True).encode())


def _annual(x: float, freq: int) -> float:
    """A per-period ratio as a year's, rounded to 4 places.

    Args:
        x: The ratio, per period.
        freq: The periods a year.

    Returns:
        x·√freq.
    """
    return round(float(x) * math.sqrt(freq), 4)


def _boot_interval(row: Array, rng: Rng) -> tuple[float, float, float, float]:
    """The stationary bootstrap's percentile and bootstrap-t intervals for one sample.

    The bootstrap-t studentizes each draw by its i.i.d. delta-method error. The blocks keep
    the dependence, so the draws' t statistics carry it.

    Args:
        row: The excess returns.
        rng: The random generator.

    Returns:
        The percentile interval's ends, then the bootstrap-t interval's.
    """
    ratio, se = ratios(row[None, :])
    draws, draw_se = ratios(row[stationary(rng, row.size, REPS)])
    low, high = np.nanquantile(draws, [0.025, 0.975])
    t_low, t_high = np.nanquantile((draws - ratio[0]) / draw_se, [0.025, 0.975])
    return low, high, ratio[0] - t_high * se[0], ratio[0] - t_low * se[0]


def _coverage_rows(y: Array, rng: Rng) -> dict[str, tuple[Array, Array]]:
    """The four intervals of each sample.

    Args:
        y: The excess returns, one sample per row.
        rng: The random generator.

    Returns:
        Each method's low and high ends.
    """
    ratio, se = ratios(y)
    hac = hac_se(influence(y))
    boot = np.full((y.shape[0], 4), np.nan)
    for i in np.flatnonzero(np.isfinite(ratio)):
        boot[i] = _boot_interval(y[i], rng)
    return {
        "delta": (ratio - Z95 * se, ratio + Z95 * se),
        "hac": (ratio - Z95 * hac, ratio + Z95 * hac),
        "percentile": (boot[:, 0], boot[:, 1]),
        "boot_t": (boot[:, 2], boot[:, 3]),
    }


def coverage(cell: Cell) -> dict:
    """How often each interval covers the true ratio, and the estimate's bias.

    Args:
        cell: A ``coverage`` or ``downside`` cell.

    Returns:
        The cell's line.
    """
    rng = np.random.default_rng(seed(cell))
    sd, theta = SD[cell.freq], cell.ratio / math.sqrt(cell.freq)
    y = mean_for(cell.process, theta, sd) + shocks(cell.process, rng, REPLICATES, cell.n, sd)
    ratio, _ = ratios(y)
    out = asdict(cell) | {"replicates": REPLICATES}
    out["undefined"] = round(float(np.mean(~np.isfinite(ratio))), 4)
    out["downside"] = round(float(np.mean((y <= 0).sum(axis=1))), 2)
    out["bias"] = _annual(np.nanmean(ratio) - theta, cell.freq)
    out["median_bias"] = _annual(np.nanmedian(ratio) - theta, cell.freq)
    out["sd"] = _annual(np.nanstd(ratio), cell.freq)
    for method, (low, high) in _coverage_rows(y, rng).items():
        hit = (low <= theta) & (theta <= high)
        out[method] = round(float(hit.mean()), 4)
        out[f"{method}_ci"] = wilson(int(hit.sum()), REPLICATES)
        # A miss is "above" when the truth is above the interval, so the interval is too low.
        out[f"{method}_above"] = round(float(np.mean(theta > high)), 4)
        out[f"{method}_below"] = round(float(np.mean(theta < low)), 4)
        out[f"{method}_width"] = _annual(np.nanmedian(high - low), cell.freq)
    return out


def _garch_pair(rng: Rng, n: int, corr: float, sd: float) -> tuple[Array, Array]:
    """Two GARCH(1,1) series that share one conditional variance, with correlated shocks.

    The first series' shocks drive the variance.

    Args:
        rng: The random generator.
        n: The periods.
        corr: The correlation of the standard shocks.
        sd: The unconditional standard deviation.

    Returns:
        The two series' shocks.
    """
    za = rng.standard_normal((REPLICATES, n + BURN))
    zb = corr * za + math.sqrt(1 - corr**2) * rng.standard_normal(za.shape)
    dev = garch_sd(za, sd)
    return (dev * za)[:, BURN:], (dev * zb)[:, BURN:]


def _pair(cell: Cell, rng: Rng) -> tuple[Array, Array]:
    """The two series of a ``difference`` cell, with their means set.

    The "iid" kind pairs a Normal series with a Student t(5) series, whose shocks share a
    Normal part with correlation ``corr``. The "garch" kind pairs two GARCH series.

    Args:
        cell: The cell.
        rng: The random generator.

    Returns:
        The first series and the second, one sample per row.
    """
    sd, n = SD[cell.freq], cell.n
    theta_a = (cell.ratio + cell.gap) / math.sqrt(cell.freq)
    theta_b = cell.ratio / math.sqrt(cell.freq)
    if cell.process == "garch":
        a, b = _garch_pair(rng, n, cell.corr, sd)
        return mean_for("garch", theta_a, sd) + a, mean_for("garch", theta_b, sd) + b
    za = rng.standard_normal((REPLICATES, n))
    zb = cell.corr * za + math.sqrt(1 - cell.corr**2) * rng.standard_normal(za.shape)
    tb = zb / np.sqrt(rng.chisquare(DF, za.shape) / DF) / math.sqrt(DF / (DF - 2))
    return mean_for("normal", theta_a, sd) + sd * za, mean_for("t5", theta_b, sd) + sd * tb


def _boot_difference(a: Array, b: Array, rng: Rng) -> float:
    """The paired stationary bootstrap's 95% critical value of the studentized difference.

    Args:
        a: The first series' excess returns.
        b: The second series'.
        rng: The random generator.

    Returns:
        The 95% quantile of |t*|, with t* studentized by the i.i.d. error.
    """
    idx = stationary(rng, a.size, REPS)
    da, db = a[idx], b[idx]
    (ra, _), (rb, _) = ratios(da), ratios(db)
    se = np.sqrt(np.mean((influence(da) - influence(db)) ** 2, axis=1) / a.size)
    d = ratios(a[None, :])[0][0] - ratios(b[None, :])[0][0]
    return float(np.nanquantile(np.abs((ra - rb - d) / se), 0.95))


def difference(cell: Cell) -> dict:
    """How often three tests reject that two Sortino ratios are equal, at 5%.

    Args:
        cell: A ``difference`` cell.

    Returns:
        The cell's line.
    """
    rng = np.random.default_rng(seed(cell))
    a, b = _pair(cell, rng)
    (ra, _), (rb, _) = ratios(a), ratios(b)
    d = ra - rb
    f = influence(a) - influence(b)
    iid = np.sqrt(np.mean(f**2, axis=1) / cell.n)
    # The bootstrap's critical value is per replicate, so it adapts to each pair's data.
    crit = np.array([_boot_difference(a[i], b[i], rng) for i in range(REPLICATES)])
    rejects = {
        "delta": np.abs(d / iid) > Z95,
        "hac": np.abs(d / hac_se(f)) > Z95,
        "boot_t": np.abs(d / iid) > crit,
    }
    out = asdict(cell) | {"replicates": REPLICATES}
    pairs = zip(a, b, strict=True)
    out["correlation"] = round(float(np.mean([np.corrcoef(x, y)[0, 1] for x, y in pairs])), 3)
    out["mean_difference"] = _annual(np.nanmean(d), cell.freq)
    for method, hit in rejects.items():
        out[method] = round(float(hit.mean()), 4)
        out[f"{method}_ci"] = wilson(int(hit.sum()), REPLICATES)
    return out


def _trials(cell: Cell, rng: Rng) -> Array:
    """One replicate's N trials: shocks with correlation ``corr``, and one edge if any.

    Args:
        cell: A ``deflated`` cell. Its ratio is the first trial's, and the rest have none.
        rng: The random generator.

    Returns:
        The trials' returns, one per row.
    """
    sd = SD[cell.freq]
    y = shocks(cell.process, rng, cell.trials, cell.n, sd)
    if cell.corr:
        common = shocks(cell.process, rng, 1, cell.n, sd)
        y = math.sqrt(cell.corr) * common + math.sqrt(1 - cell.corr) * y
    if cell.ratio:
        y[0] += mean_for(cell.process, cell.ratio / math.sqrt(cell.freq), sd)
    return y


def _judge(y: Array, trials: int) -> tuple[bool, ...]:
    """The verdicts on one replicate's best trial, by Sortino ratio and by Sharpe ratio.

    Args:
        y: The trials' returns, one per row.
        trials: N.

    Returns:
        Whether the naive ratio, the deflated Sortino ratio with the i.i.d. error and with
        the HAC error, and the DSR promote their best trial. Then whether each of the last
        three's best trial is the first, the one with an edge.
    """
    s, se = ratios(y)
    hac = hac_se(influence(y))
    k = int(np.nanargmax(s))
    s0 = expected_max(trials, float(np.nanvar(s, ddof=1)))
    sharpes = y.mean(axis=1) / y.std(axis=1, ddof=1)
    j = int(np.argmax(sharpes))
    deflated = N01.cdf((s[k] - s0) / se[k]) >= LEVEL
    deflated_hac = N01.cdf((s[k] - s0) / hac[k]) >= LEVEL
    sharpe = dsr(y[j].tolist(), trials, float(np.var(sharpes, ddof=1))) >= LEVEL
    naive = N01.cdf(s[k] / se[k]) >= LEVEL
    return naive, deflated, deflated_hac, sharpe, k == 0, k == 0, j == 0


def deflated(cell: Cell) -> dict:
    """How often each rule promotes the best of N trials, and finds the edge if one exists.

    Args:
        cell: A ``deflated`` cell.

    Returns:
        The cell's line.
    """
    rng = np.random.default_rng(seed(cell))
    v = np.array([_judge(_trials(cell, rng), cell.trials) for _ in range(REPLICATES)])
    out = asdict(cell) | {"replicates": REPLICATES}
    rules = ("naive", "deflated", "deflated_hac", "dsr")
    for i, rule in enumerate(rules):
        out[rule] = round(float(v[:, i].mean()), 4)
        out[f"{rule}_ci"] = wilson(int(v[:, i].sum()), REPLICATES)
    if cell.ratio:
        for i, rule in enumerate(rules[1:]):
            found = v[:, i + 1] & v[:, i + 4]
            out[f"{rule}_found"] = round(float(found.mean()), 4)
    return out


def choices(cell: Cell) -> dict:
    """What the target and the divisor do to the ratio and its spread, on Normal returns.

    Args:
        cell: A ``choices`` cell, whose ratio is the annual Sharpe ratio.

    Returns:
        The cell's line: each estimator's true value, mean, spread and the years for a 95%
        interval to clear 0.
    """
    rng = np.random.default_rng(seed(cell))
    sd, f = SD[cell.freq], cell.freq
    mu, k = cell.ratio / math.sqrt(f) * sd, TARGET_RF / f
    y = mu + sd * rng.standard_normal((2 * REPLICATES, cell.n))
    below = (y <= 0).sum(axis=1)
    p = N01.cdf(-mu / sd)
    # Each estimator's true value, from the closed form, and its estimates on the samples.
    estimators = {
        "sharpe": (mu / sd, y.mean(axis=1) / y.std(axis=1, ddof=1)),
        "sortino_n": (normal_ratio(mu, sd), ratios(y)[0]),
        "sortino_below": (
            normal_ratio(mu, sd) * math.sqrt(p),
            y.mean(axis=1) / np.sqrt((np.minimum(y, 0) ** 2).sum(axis=1) / below),
        ),
        "sortino_rf": (normal_ratio(mu - k, sd), ratios(y - k)[0]),
    }
    out = asdict(cell) | {"replicates": 2 * REPLICATES}
    years = cell.n / f
    for name, (truth, est) in estimators.items():
        spread = float(np.nanstd(est)) * math.sqrt(f)
        out[name] = {
            "true": _annual(truth, f),
            "mean": _annual(np.nanmean(est), f),
            "sd": round(spread, 4),
            "years_to_clear": round(
                (Z95 * spread * math.sqrt(years) / (truth * math.sqrt(f))) ** 2, 1
            ),
        }
    return out


def maxnull(cell: Cell) -> dict:
    """How often a threshold from the maximum's null distribution promotes the best trial.

    Args:
        cell: A ``maxnull`` cell, with the trials of a ``deflated`` one.

    Returns:
        The cell's line.
    """
    rng = np.random.default_rng(seed(cell))
    v = np.array([followup.judge_max(_trials(cell, rng), rng) for _ in range(REPLICATES)])
    return followup.summarise_max(asdict(cell), v, REPLICATES)


def real(cell: Cell) -> dict:
    """How often each interval covers a real series' ratio, on bootstrap samples of it.

    Args:
        cell: A ``real`` cell, whose process is the series' symbol.

    Returns:
        The cell's line.
    """
    rng = np.random.default_rng(seed(cell))
    daily = followup.load(cell.process)
    series = daily if cell.freq == DAILY else followup.monthly(daily)
    theta, y = followup.real_samples(series, cell.n, rng, REPLICATES)
    out = asdict(cell) | {"replicates": REPLICATES, "length": int(series.size),
                          "true": followup.annual(theta, cell.freq)}  # fmt: skip
    for method, (low, high) in _coverage_rows(y, rng).items():
        hit = (low <= theta) & (theta <= high)
        out[method] = round(float(hit.mean()), 4)
        out[f"{method}_ci"] = wilson(int(hit.sum()), REPLICATES)
    return out


RUN = {"choices": choices, "coverage": coverage, "downside": coverage, "real": real,
       "difference": difference, "deflated": deflated, "maxnull": maxnull}  # fmt: skip


def cells() -> list[Cell]:
    """Every cell of the study, in the order of the results file.

    Returns:
        The cells.
    """
    out = [Cell("choices", "normal", DAILY, 3 * DAILY, s) for s in (0.5, 1.0, 2.0)]
    lengths = [(DAILY, 1), (DAILY, 3), (DAILY, 10), (MONTHLY, 3), (MONTHLY, 10)]
    out += [Cell("coverage", p, f, y * f, s) for p in PROCESSES
            for f, y in lengths for s in (0.0, 0.5, 1.0, 2.0)]  # fmt: skip
    out += [Cell("downside", p, MONTHLY, n, s) for p in ("normal", "t5")
            for n in (12, 24, 36, 60, 120, 240) for s in (0.5, 1.0, 2.0, 3.0)]  # fmt: skip
    out += [Cell("difference", k, DAILY, y * DAILY, 1.0, corr=c, gap=g) for k in ("iid", "garch")
            for c in (0.5, 0.9) for y in (3, 10) for g in (0.0, 0.5)]  # fmt: skip
    out += [Cell("deflated", p, DAILY, y * DAILY, 0.0, trials=t, corr=c)
            for p, c in (("normal", 0.0), ("normal", 0.5), ("t5", 0.0), ("garch", 0.0))
            for t in (2, 10, 50, 200) for y in (3, 10)]  # fmt: skip
    out += [Cell("deflated", "normal", DAILY, y * DAILY, s, trials=t)
            for s in (1.0, 2.0) for t in (10, 50) for y in (3, 10)]  # fmt: skip
    out += [Cell("maxnull", p, DAILY, y * DAILY, 0.0, trials=t, corr=c)
            for p, c in (("normal", 0.0), ("normal", 0.5), ("garch", 0.0))
            for t in (10, 50) for y in (3, 10)]  # fmt: skip
    out += [Cell("maxnull", "normal", DAILY, y * DAILY, s, trials=t)
            for s in (1.0, 2.0) for t in (10, 50) for y in (3, 10)]  # fmt: skip
    out += [Cell("real", k, f, y * f, 0.0) for k in followup.SERIES
            for f, y in ((DAILY, 3), (DAILY, 10), (MONTHLY, 3), (MONTHLY, 10))]  # fmt: skip
    return out


def run(cell: Cell) -> dict:
    """Run one cell.

    Args:
        cell: The cell.

    Returns:
        Its line.
    """
    return RUN[cell.experiment](cell)


def main() -> None:
    """Run every cell, in parallel, and write the results in the cells' order."""
    every, named = cells(), set(sys.argv[1:])
    todo = [c for c in every if not named or c.experiment in named]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=8) as pool:
        found = zip(todo, pool.map(run, todo), strict=True)
        done = {json.dumps(asdict(c), sort_keys=True): line for c, line in found}
    # The other experiments keep their lines, so a named run doesn't redo them.
    kept = {} if not named or not OUT.is_file() else {
        json.dumps({k: line[k] for k in asdict(every[0])}, sort_keys=True): line
        for line in map(json.loads, OUT.read_text().splitlines())}  # fmt: skip
    lines = [(kept | done)[json.dumps(asdict(c), sort_keys=True)] for c in every]
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))


if __name__ == "__main__":
    main()
