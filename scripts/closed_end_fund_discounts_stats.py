"""Statistical helpers for the ``closed-end-fund-discounts-within-type`` study (#4713)."""

from __future__ import annotations

import math

import numpy as np


def lo_eta(q: int, rho1: float) -> float:
    """Compute Lo's (2002) annualisation factor for lag-1 autocorrelation.

    Args:
        q: Periods a year (252 daily or 12 monthly).
        rho1: Sample lag-1 autocorrelation of excess returns.
    """
    denom = 1.0 + 2.0 * sum((1.0 - k / q) * (rho1**k) for k in range(1, q))
    return q / math.sqrt(max(q * denom, 1e-12))


def block_bootstrap_monthly_sr(
    excess: np.ndarray, block: int = 6, reps: int = 5000, seed: int = 0
) -> tuple[float, float]:
    """Compute a circular block bootstrap 95% interval for annualised monthly Sharpe.

    Args:
        excess: Monthly excess returns over bills.
        block: Circular block length in months.
        reps: Number of bootstrap draws.
        seed: Random seed.
    """
    rng = np.random.default_rng(seed)
    n, n_blocks = len(excess), math.ceil(len(excess) / block)
    srs = np.empty(reps, dtype=float)
    # Resample contiguous circular blocks to preserve short-horizon autocorrelation.
    for r in range(reps):
        starts = rng.integers(0, n, size=n_blocks)
        sample = excess[np.concatenate([(np.arange(block) + s) % n for s in starts])[:n]]
        sd = sample.std(ddof=1)
        srs[r] = (sample.mean() / sd) * math.sqrt(12) if sd > 0 else 0.0
    lo, hi = np.percentile(srs, [2.5, 97.5])
    return float(lo), float(hi)


def unpaired_sharpe_diff_test(
    e1: np.ndarray, e2: np.ndarray, q: int = 12, reps: int = 5000, seed: int = 1
) -> dict[str, float]:
    """Compare annualised Sharpe ratios across two non-overlapping windows.

    Args:
        e1: Excess returns in the first window.
        e2: Excess returns in the second window.
        q: Periods a year.
        reps: Number of circular block bootstrap draws.
        seed: Random seed.
    """
    sr1 = (e1.mean() / e1.std(ddof=1)) * math.sqrt(q)
    sr2 = (e2.mean() / e2.std(ddof=1)) * math.sqrt(q)
    # Independent-sample SE plus circular block resampling for non-overlapping windows.
    diff = sr2 - sr1
    se1 = math.sqrt((1.0 + 0.5 * (sr1**2) / q) / len(e1)) * math.sqrt(q)
    se2 = math.sqrt((1.0 + 0.5 * (sr2**2) / q) / len(e2)) * math.sqrt(q)
    se = math.sqrt(se1**2 + se2**2)
    z = diff / se if se > 0 else 0.0
    rng, block = np.random.default_rng(seed), 6
    diffs = np.empty(reps, dtype=float)
    for r in range(reps):
        s1 = rng.integers(0, len(e1), size=math.ceil(len(e1) / block))
        s2 = rng.integers(0, len(e2), size=math.ceil(len(e2) / block))
        x1 = e1[np.concatenate([(np.arange(block) + s) % len(e1) for s in s1])[: len(e1)]]
        x2 = e2[np.concatenate([(np.arange(block) + s) % len(e2) for s in s2])[: len(e2)]]
        diffs[r] = (x2.mean() / x2.std(ddof=1) - x1.mean() / x1.std(ddof=1)) * math.sqrt(q)
    ci_lo, ci_hi = np.percentile(diffs, [2.5, 97.5])
    p_boot = float((np.sum(np.abs(diffs - diffs.mean()) >= abs(diff)) + 1) / (reps + 1))
    return {
        "sr_first": round(sr1, 4),
        "sr_second": round(sr2, 4),
        "diff": round(diff, 4),
        "ci_lo": round(float(ci_lo), 4),
        "ci_hi": round(float(ci_hi), 4),
        "z": round(z, 3),
        "p_asymp": round(math.erfc(abs(z) / math.sqrt(2.0)), 4),
        "p_boot": round(p_boot, 4),
    }


def simulate_sprt(
    annual_sr: float,
    *,
    true_sr: float,
    q: int = 52,
    look_every: int = 4,
    floor_obs: int = 20,
    cap_years: int = 30,
    alpha: float = 0.05,
    beta: float = 0.20,
    reps: int = 5000,
    seed: int = 42,
) -> dict[str, float]:
    """Simulate plug-in Wald SPRT on weekly returns with monthly looks.

    Args:
        annual_sr: Planned live annual Sharpe ratio under the alternative.
        true_sr: True annual Sharpe ratio generating the simulated paths.
        q: Periods a year.
        look_every: Observations between sequential looks.
        floor_obs: Minimum observations before the first look.
        cap_years: Maximum horizon in years.
        alpha: Target one-sided false-positive rate.
        beta: Target false-negative rate.
        reps: Number of simulated paths.
        seed: Random seed.
    """
    rng = np.random.default_rng(seed)
    mu1, mu_true = annual_sr / math.sqrt(q), true_sr / math.sqrt(q)
    # Use Wald boundaries with sample variance estimated from each simulated weekly path.
    upper, lower = math.log((1.0 - beta) / alpha), math.log(beta / (1.0 - alpha))
    max_obs = cap_years * q
    looks = list(range(max(floor_obs, look_every), max_obs + 1, look_every))
    if looks[-1] != max_obs:
        looks.append(max_obs)
    confirmed, rejected = 0, 0
    times = np.full(reps, float(cap_years), dtype=float)
    for r in range(reps):
        x = rng.normal(mu_true, 1.0, size=max_obs)
        csum, csum2 = np.cumsum(x), np.cumsum(x * x)
        for n in looks:
            mean_n = csum[n - 1] / n
            var_n = max((csum2[n - 1] - n * mean_n * mean_n) / (n - 1), 1e-12)
            llr = (mu1 / var_n) * (csum[n - 1] - 0.5 * n * mu1)
            if llr >= upper:
                confirmed += 1
                times[r] = n / q
                break
            if llr <= lower:
                rejected += 1
                times[r] = n / q
                break
    return {
        "confirm_rate": round(confirmed / reps, 4),
        "reject_rate": round(rejected / reps, 4),
        "median_years": round(float(np.median(times)), 2),
        "p90_years": round(float(np.percentile(times, 90)), 2),
    }
