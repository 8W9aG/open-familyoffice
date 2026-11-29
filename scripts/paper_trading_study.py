"""Measure how long a paper trade must run to confirm or reject a candidate (#32, RQ5).

A candidate's paper trade earns a live Sharpe ratio that the study fixes. P3 of the
soundness checklist expects about half the backtest's. Each replicate runs one paper trade
of up to :data:`CAP` years and applies three rules to the same path:

- **Fixed.** Run the length that a one-sided test needs for the planned Sharpe ratio, at
  :data:`ALPHA` with power 1 − :data:`BETA`. Then test once.
- **Peek.** Test at :data:`ALPHA` at every check, and confirm at the first pass.
- **Wald.** The sequential probability ratio test of a zero mean against the planned mean,
  at every look. The variance comes from the record so far.

Checks fall at each month-end, or at each period when a period is longer. Bets are checked
each week of the season. No check comes before :data:`MIN_OBS` observations.

Run it with ``uv run python scripts/paper_trading_study.py``. It writes
``papers/paper-trading-length/results.jsonl``, one line per cell, with every seed set.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "paper-trading-length" / "results.jsonl"
SEED = 32  # the issue's number: every cell's generator starts from it
ALPHA, BETA = 0.05, 0.20  # the one-sided level, and one minus the planned power
Z = statistics.NormalDist()
Z_ALPHA, Z_BETA = Z.inv_cdf(1 - ALPHA), Z.inv_cdf(1 - BETA)
UPPER = math.log((1 - BETA) / ALPHA)  # Wald's boundary to confirm
LOWER = math.log(BETA / (1 - ALPHA))  # Wald's boundary to reject
REPLICATES = 2000  # replicates per cell
CHUNK = 250  # replicates simulated at once, to bound the memory
CAP = 30  # the longest paper trade, in years or seasons
# The horizons, each with its periods a year. An hour is one of 6.5 a trading day.
HORIZONS = {"hourly": 1638, "daily": 252, "weekly": 52, "monthly": 12, "quarterly": 4}
LIVE = (0.5, 1.0, 1.5)  # the planned live Sharpe ratios a year: half of a backtest's 1, 2, 3
DF = 4  # the fat-tailed variant's Student-t degrees of freedom
ODDS = 2.3  # the bets' decimal odds
EDGE = 0.03  # the bets' planned edge: the expected return per unit staked
BET_SD = ODDS * math.sqrt((1 + EDGE) / ODDS * (1 - (1 + EDGE) / ODDS))  # one bet's s.d.
BETS_A_WEEK, SEASON_WEEKS = 26, 38  # the bets a week of the season, and its weeks
BETS_A_SEASON = BETS_A_WEEK * SEASON_WEEKS  # 988
CHECKS_A_YEAR = 12  # month-end checks, for horizons with a period of a month or less
WORKERS = 4  # cells run at once: an hourly chunk holds about 100 MB per array
# The fewest observations before any check. The rules estimate the variance from the record,
# and from a handful of returns that estimate can be near 0, which decides at once.
MIN_OBS = 20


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


def fixed_length(sr: float, moments: float = 1.0) -> int:
    """The observations a one-sided test at ALPHA with power 1 − BETA needs.

    Args:
        sr: The planned Sharpe ratio per observation.
        moments: The PSR's moment factor, 1 − γ₃·SR + (γ₄ − 1)/4·SR², 1 for normal returns.

    Returns:
        The number of observations, rounded up.
    """
    return math.ceil(moments * ((Z_ALPHA + Z_BETA) / sr) ** 2)


def returns(rng: np.random.Generator, shape: tuple[int, int], mean: float, fat: bool) -> np.ndarray:
    """Returns with unit variance and the given mean: normal, or Student-t with DF.

    Args:
        rng: The generator.
        shape: Replicates by periods.
        mean: The mean per period.
        fat: True for Student-t shocks, scaled to unit variance.

    Returns:
        The returns.
    """
    if not fat:
        return mean + rng.standard_normal(shape)
    return mean + rng.standard_t(DF, shape) * math.sqrt((DF - 2) / DF)


def bets(rng: np.random.Generator, shape: tuple[int, int], edge: float) -> np.ndarray:
    """Each bet's return per unit staked, at ODDS, with the given edge.

    The bet wins with probability (1 + edge)/ODDS, and then returns ODDS − 1. Otherwise it
    loses its stake.

    Args:
        rng: The generator.
        shape: Replicates by bets.
        edge: The expected return per unit staked.

    Returns:
        The returns.
    """
    wins = rng.random(shape) < (1 + edge) / ODDS
    return np.where(wins, ODDS - 1, -1.0)


def decide(x: np.ndarray, checks: np.ndarray, planned: float, fixed: int) -> dict:
    """Apply the three rules to each replicate's record.

    Args:
        x: Replicates by observations.
        checks: The observation counts at which the record is checked, in order.
        planned: The planned mean per observation, the alternative of Wald's test.
        fixed: The fixed rule's length, in observations.

    Returns:
        For each rule, its per-replicate outcome. "fixed" and "peek" give True to confirm.
        "wald" gives 1 to confirm, −1 to reject and 0 when undecided at the cap. "at" gives
        each replicate's index into ``checks`` at its decision, or the last check.
    """
    n = checks.astype(float)
    total = np.cumsum(x, axis=1)[:, checks - 1]
    squares = np.cumsum(x * x, axis=1)[:, checks - 1]
    mean = total / n
    var = np.maximum((squares - n * mean**2) / (n - 1), 1e-12)  # the sample variance
    t = mean / np.sqrt(var / n)
    llr = planned / var * (total - n * planned / 2)
    passed = t > Z_ALPHA
    peek = passed.any(axis=1)
    up, down = llr >= UPPER, llr <= LOWER
    first_up = np.where(up.any(axis=1), up.argmax(axis=1), len(checks))
    first_down = np.where(down.any(axis=1), down.argmax(axis=1), len(checks))
    wald = np.where(first_up < first_down, 1, np.where(first_down < first_up, -1, 0))
    at = np.minimum(np.minimum(first_up, first_down), len(checks) - 1)
    head = x[:, :fixed]
    fixed_t = head.mean(axis=1) / np.sqrt(head.var(axis=1, ddof=1) / fixed)
    first_pass = np.where(peek, passed.argmax(axis=1), len(checks) - 1)
    return {"fixed": fixed_t > Z_ALPHA, "peek": peek, "wald": wald, "at": at,
            "peek_at": first_pass}  # fmt: skip


def schedule(kind: str, label: str, live: float) -> tuple[int, float, np.ndarray]:
    """A cell's observations a year, its planned mean per observation, and its looks.

    Args:
        kind: "returns", "fat" or "bets".
        label: The horizon, or "season" for the bets.
        live: The planned live Sharpe ratio a year. The bets plan for EDGE instead.

    Returns:
        The observations a year, the planned mean of the standardised observations, and
        the observation counts at each look, none before MIN_OBS.
    """
    if kind == "bets":
        looks = np.arange(BETS_A_WEEK, CAP * BETS_A_SEASON + 1, BETS_A_WEEK)
        # The bets are standardised, so the planned mean is the Sharpe ratio of one bet.
        return BETS_A_SEASON, EDGE / BET_SD, looks[looks >= MIN_OBS]
    per_year = HORIZONS[label]
    step = max(1, round(per_year / CHECKS_A_YEAR))
    looks = np.arange(step, CAP * per_year + 1, step)
    return per_year, live / math.sqrt(per_year), looks[looks >= MIN_OBS]


def cell(kind: str, label: str, live: float, factor: float) -> dict:
    """One cell: a horizon or the bets, a planned live Sharpe ratio, and the true edge.

    Args:
        kind: "returns", "fat" or "bets".
        label: The horizon, or "season" for the bets.
        live: The planned live Sharpe ratio a year, or the bets' planned edge.
        factor: The true edge over the planned one: 1 for the planned edge, 0 for none,
            and 0.5 for a decay that is twice the plan's.

    Returns:
        The cell's line of results.
    """
    rng = np.random.default_rng([SEED, ["returns", "fat", "bets"].index(kind),
                                 list(HORIZONS).index(label) if label in HORIZONS else 9,
                                 round(live * 100), round(factor * 100)])  # fmt: skip
    per_year, planned, checks = schedule(kind, label, live)
    sd = BET_SD
    fixed = fixed_length(planned)
    length = max(int(checks[-1]), fixed)
    outcomes: dict[str, list] = {"fixed": [], "peek": [], "wald": [], "at": [], "peek_at": []}
    for start in range(0, REPLICATES, CHUNK):
        shape = (min(CHUNK, REPLICATES - start), length)
        if kind == "bets":
            x = bets(rng, shape, EDGE * factor) / sd
        else:
            x = returns(rng, shape, planned * factor, kind == "fat")
        for k, v in decide(x, checks, planned, fixed).items():
            outcomes[k].extend(v.tolist())
    years = checks / per_year
    wald = np.array(outcomes["wald"])
    at = years[np.array(outcomes["at"])]
    counts = {"fixed": sum(outcomes["fixed"]), "peek": sum(outcomes["peek"]),
              "wald": int((wald == 1).sum())}  # fmt: skip
    return {
        "kind": kind, "horizon": label, "per_year": per_year, "live": live,
        "factor": factor, "edge": factor == 1, "replicates": REPLICATES, "cap_years": CAP,
        "fixed_years": fixed / per_year,
        "confirm": {k: v / REPLICATES for k, v in counts.items()},
        "confirm_ci": {k: wilson(v, REPLICATES) for k, v in counts.items()},
        "wald_reject": float((wald == -1).mean()), "wald_undecided": float((wald == 0).mean()),
        "wald_median_years": float(np.median(at)), "wald_p90_years": float(np.quantile(at, 0.9)),
        "peek_median_years": float(np.median(years[np.array(outcomes["peek_at"])])),
    }  # fmt: skip


def _run(args: tuple) -> dict:
    """Run one cell.

    Args:
        args: The arguments of :func:`cell`.
    """
    return cell(*args)


def main() -> None:
    """Run every cell in parallel and write the results in a fixed order."""
    cells = [("returns", h, s, f) for h in HORIZONS for s in LIVE for f in (1.0, 0.0)]
    cells += [("fat", "daily", s, f) for s in LIVE for f in (1.0, 0.0)]
    cells += [("bets", "season", EDGE, f) for f in (1.0, 0.0)]
    # A decay twice the plan's: the true edge is half the planned one (#32's review).
    cells += [("returns", h, s, 0.5) for h in ("daily", "monthly") for s in LIVE[1:]]
    cells += [("bets", "season", EDGE, 0.5)]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        lines = list(pool.map(_run, cells))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    for line in lines:
        print(json.dumps(line, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
