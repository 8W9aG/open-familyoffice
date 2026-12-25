"""Run #3787's nine tests: causal filters against the fixed windows that they replace.

The nine tests, the universes, the costs and the grid of memories were posted on #3787 before
any result. The steps are in ``scripts/causal_filters_model.py``. The data was already on this
machine, in private stores: Yahoo's daily bars, FRED's DTB3 and football-data's matches. Only
derived results go to ``papers/causal-filters/results.jsonl``:

    uv run python scripts/causal_filters_study.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import causal_filters_data as data  # noqa: E402
import causal_filters_model as cf  # noqa: E402
import gdelt_volume_model as gm  # noqa: E402

from open_familyoffice.evaluation.stats import sharpe_test  # noqa: E402
from open_familyoffice.evaluation.stats.scoring import compare  # noqa: E402
from open_familyoffice.filters import har  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "causal-filters" / "results.jsonl"
LEDGER = Path.home() / ".cache" / "open-familyoffice" / "i3787" / "ledger"
FAMILY = "causal-filters"  # the ledger's family of the nine tests
LEAST = 5  # the matches that both teams need this season before a forecast
YEAR = 252  # the trading days in a year
BLOCK, REPS, SEED = 10, 4999, 3787  # the Sharpe tests' bootstrap
TESTS = {
    "F1": "Kalman beta against the 252-day beta, hedging error",
    "F2": "shrunk 252-day beta against the unshrunk one, hedging error",
    "F3": "Kalman hedge ratio against the 252-day one, hedging error",
    "F4": "HAR variance against the 22-day mean, QLIKE",
    "F5": "shrunk goal difference against the raw one, squared error",
    "S1": "betting against beta, Kalman beta against the 252-day beta",
    "S2": "betting against beta, shrunk beta against the unshrunk one",
    "S3": "pairs, Kalman spread against the 252-day spread",
    "S4": "volatility-managed funds, HAR variance against the 22-day mean",
}


def daily(day_of: Sequence[date], values: np.ndarray) -> tuple[list[date], np.ndarray]:
    """The mean of the finite values of each row, for the rows that have one.

    Args:
        day_of: Each row's day.
        values: One row a day.

    Returns:
        The days with a value, and their means.
    """
    seen = np.isfinite(values).any(axis=1)
    return [d for d, s in zip(day_of, seen, strict=True) if s], np.nanmean(values[seen], axis=1)


def forecast_test(name: str, day_of: Sequence[date], new: np.ndarray,
                  old: np.ndarray) -> list[dict[str, Any]]:  # fmt: skip
    """One forecast test, on the days and series that both models forecast.

    Args:
        name: The test, one of :data:`TESTS`.
        day_of: Each row's day.
        new: The filter's losses, one row a day.
        old: The fixed window's losses.

    Returns:
        The test, and the gain in each year.
    """
    both = np.isfinite(new) & np.isfinite(old)
    days, a = daily(day_of, np.where(both, new, np.nan))
    _, b = daily(day_of, np.where(both, old, np.nan))
    d = compare(a.tolist(), b.tolist())
    years = np.array([x.year for x in days])
    return [
        {"kind": "forecast", "test": name, "new": a.mean(), "old": b.mean(),
         "gain": 100 * (1 - a.mean() / b.mean()), "error": 100 * d.se / b.mean(),
         "statistic": d.statistic, "p": gm.one_sided(d.statistic), "days": len(days),
         "rows": int(both.sum()), "first": days[0].isoformat(), "last": days[-1].isoformat()},
        {"kind": "years", "test": name, "years": np.unique(years).tolist(),
         "gain": [100 * (1 - a[years == y].mean() / b[years == y].mean())
                  for y in np.unique(years)]},
    ]  # fmt: skip


def sharpe(returns: np.ndarray) -> float:
    """The annual Sharpe ratio of daily returns that are already over bills.

    Args:
        returns: The returns.

    Returns:
        The ratio, with 252 days a year.
    """
    return float(returns.mean() / returns.std() * math.sqrt(YEAR))


def rule(name: str, arm: str, weights: np.ndarray, returns: np.ndarray,
         keep: np.ndarray) -> tuple[dict[str, Any], np.ndarray]:  # fmt: skip
    """One arm of a Sharpe test: its figures and its daily net returns.

    Args:
        name: The test.
        arm: "new" for the filter, or "old" for the fixed window.
        weights: The weights held over each day.
        returns: Each day's returns over bills.
        keep: The days that the test scores.

    Returns:
        The arm's record, and its net returns on the days kept.
    """
    after, before = cf.net(weights, returns)[keep], cf.net(weights, returns, 0.0, 0.0)[keep]
    traded = np.abs(np.diff(weights, axis=0)).sum(axis=1)[keep[1:]]
    return {"kind": "rule", "test": name, "arm": arm, "sharpe": sharpe(after),
            "gross_sharpe": sharpe(before), "mean": float(after.mean() * YEAR),
            "volatility": float(after.std() * math.sqrt(YEAR)),
            "turnover": float(traded.mean() * YEAR),
            "exposure": float(np.abs(weights[keep]).sum(axis=1).mean())}, after  # fmt: skip


def sharpe_line(job: tuple[str, np.ndarray, np.ndarray, str, str]) -> dict[str, Any]:
    """One Sharpe test, with Ledoit and Wolf's studentised bootstrap.

    Args:
        job: The test, each arm's net returns (the filter's first), and the first and last day.

    Returns:
        The test's record, with the difference a year.
    """
    name, new, old, first, last = job
    d = sharpe_test.bootstrap_test(new.tolist(), old.tolist(), BLOCK, reps=REPS, seed=SEED)
    year = math.sqrt(YEAR)
    return {"kind": "sharpe", "test": name, "difference": d.delta * year, "error": d.se * year,
            "p": d.p_value, "days": len(new), "first": first, "last": last}  # fmt: skip


Job = tuple[str, np.ndarray, np.ndarray, str, str]


def arms(name: str, day_of: Sequence[date], returns: np.ndarray, new: np.ndarray,
         old: np.ndarray) -> tuple[list[dict[str, Any]], Job]:  # fmt: skip
    """Both arms of a Sharpe test, from the first day that both hold something.

    Args:
        name: The test.
        day_of: Each row's day.
        returns: Each day's returns over bills.
        new: The filter's weights.
        old: The fixed window's weights.

    Returns:
        The two arms' records, and the test's job for :func:`sharpe_line`.
    """
    held = [np.abs(w).sum(axis=1) > 0 for w in (new, old)]
    first = max(int(np.argmax(h)) for h in held)
    keep = np.arange(len(returns)) >= first
    (a, x), (b, y) = (rule(name, arm, w, returns, keep) for arm, w in (("new", new), ("old", old)))
    return [a, b], (name, x, y, day_of[first].isoformat(), day_of[-1].isoformat())


def memories(name: str, choice: np.ndarray, use: np.ndarray) -> dict[str, Any]:
    """How often the filter chose each memory, over the series and days scored.

    Args:
        name: The test.
        choice: Each day's place in :data:`cf.MEMORIES`.
        use: The series and days scored.

    Returns:
        The record, with each memory's share.
    """
    share = {str(m): float((choice[use] == i).mean()) for i, m in enumerate(cf.MEMORIES)}
    return {"kind": "memories", "test": name, "share": share}


def windows(name: str, day_of: Sequence[date], losses: dict[int, np.ndarray],
            new: np.ndarray) -> dict[str, Any]:  # fmt: skip
    """Each fixed window's mean daily loss beside the filter's, on the same days and series.

    Args:
        name: The test.
        day_of: Each row's day.
        losses: Each window's losses.
        new: The filter's losses.

    Returns:
        The record.
    """
    both = np.isfinite(new) & np.all([np.isfinite(v) for v in losses.values()], axis=0)
    mean = {str(k): float(daily(day_of, np.where(both, v, np.nan))[1].mean())
            for k, v in losses.items()}  # fmt: skip
    return {"kind": "windows", "test": name, "old": mean,
            "new": float(daily(day_of, np.where(both, new, np.nan))[1].mean())}  # fmt: skip


Study = tuple[list[dict[str, Any]], list[Job]]


def month_starts(day_of: Sequence[date]) -> np.ndarray:
    """The first trading day of each month. New weights trade at the close before it.

    Args:
        day_of: The trading days.

    Returns:
        One boolean for each day.
    """
    return np.array([i == 0 or d.month != day_of[i - 1].month for i, d in enumerate(day_of)])


def betas(day_of: Sequence[date], y: np.ndarray, market: np.ndarray, bills: np.ndarray) -> Study:
    """F1, F2, S1 and S2: the stocks' market betas.

    Args:
        day_of: The trading days.
        y: Each stock's daily return, T by N.
        market: The market's daily return.
        bills: The bills' daily return.

    Returns:
        The records, and the Sharpe tests' jobs.
    """
    x = np.repeat(market[:, None], y.shape[1], axis=1)
    path, choice = cf.kalman_path(y, x, 1.0, drift_intercept=False)
    use = cf.ready(y)
    fixed = {w: cf.rolling_beta(y, x, w) for w in cf.WINDOWS}
    slope = fixed[cf.WINDOW]["slope"]
    shrunk, weight = cf.shrunk_betas(slope, fixed[cf.WINDOW]["error"])

    def loss(beta: np.ndarray) -> np.ndarray:
        """Each stock's squared hedging error.

        Args:
            beta: The betas.

        Returns:
            The errors, NaN where a stock is not scored.
        """
        return np.where(use, (y - beta * x) ** 2, np.nan)

    kal = path.coefficients[:, :, 1]
    out = [*forecast_test("F1", day_of, loss(kal), loss(slope)),
           *forecast_test("F2", day_of, loss(shrunk), loss(slope)),
           windows("F1", day_of, {w: loss(f["slope"]) for w, f in fixed.items()}, loss(kal)),
           memories("F1", choice, use),
           {"kind": "shrinkage", "test": "F2", "weight": float(np.nanmean(weight[cf.BURN:]))},
           {"kind": "shape", "test": "F1", "days": [d.isoformat() for d in day_of[-756::21]],
            **{k: np.nanstd(v[-756::21], axis=1).tolist()
               for k, v in (("kalman", kal), ("old", slope), ("shrunk", shrunk))}}]  # fmt: skip
    month = month_starts(day_of)
    known = cf.ready_before(y)  # a stock is picked at the close before the day it is held
    over = y - bills[:, None]
    held = {k: cf.beta_weights(b, known & np.isfinite(b), month)
            for k, b in (("old", slope), ("S1", kal), ("S2", shrunk))}  # fmt: skip
    jobs = []
    for name in ("S1", "S2"):
        records, job = arms(name, day_of, over, held[name], held["old"])
        out += records
        jobs.append(job)
    return out, jobs


def legs(y: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, ...]:
    """Each pair's returns on the days that both legs have one, and its log prices.

    Args:
        y: Each pair's first leg's daily return, T by N.
        x: The second leg's.

    Returns:
        The two legs' returns, then their log total-return prices. The second leg's price has
        the mean of its first :data:`cf.WINDOW` days taken off. No day so early is scored.
    """
    seen = np.isfinite(y + x)
    y, x = np.where(seen, y, np.nan), np.where(seen, x, np.nan)
    a, b = (np.where(seen, np.cumsum(np.log1p(np.nan_to_num(r)), axis=0), np.nan) for r in (y, x))
    for j in range(b.shape[1]):
        b[:, j] -= b[seen[:, j], j][: cf.WINDOW].mean()
    return y, x, a, b


def book(z: np.ndarray, hedge: np.ndarray, use: np.ndarray, delay: int = 1) -> np.ndarray:
    """The pairs rule's weights over every pair, each pair with an equal share.

    Args:
        z: Each pair's spread at each close, in standard deviations.
        hedge: The hedge ratios.
        use: The pairs scored on each day.
        delay: The days from a close to the first return that its position earns.

    Returns:
        T by 2N weights, each pair's first leg and then its second.
    """
    w = np.zeros((len(z), 2 * z.shape[1]))
    for j in range(z.shape[1]):
        score = np.where(use[:, j], z[:, j], np.nan)
        w[delay:, 2 * j : 2 * j + 2] = cf.pair_weights(score, hedge[:, j])[:-delay]
    return w / np.maximum(1, use.sum(axis=1))[:, None]


def pairs(day_of: Sequence[date], y: np.ndarray, x: np.ndarray, bills: np.ndarray) -> Study:
    """F3 and S3: the pairs' hedge ratios, and the rule that trades their spreads.

    Args:
        day_of: The trading days.
        y: Each pair's first leg's daily return, T by N. NaN where it has none.
        x: The second leg's.
        bills: The bills' daily return.

    Returns:
        The records, and the Sharpe test's job.
    """
    y, x, a, b = legs(y, x)
    path, choice = cf.kalman_path(a, b, 1.0, drift_intercept=True)
    use = cf.ready(y)
    fixed = {w: cf.rolling_beta(a, b, w) for w in cf.WINDOWS}
    ols = fixed[cf.WINDOW]
    kal = path.coefficients[:, :, 1]

    def loss(hedge: np.ndarray) -> np.ndarray:
        """Each pair's squared hedging error.

        Args:
            hedge: The hedge ratios.

        Returns:
            The errors, NaN where a pair is not scored.
        """
        return np.where(use, (y - hedge * x) ** 2, np.nan)

    new = book(cf.surprise(a, path), kal, use)
    old = book(cf.residual(a, b, ols), ols["slope"], use)
    records, job = arms("S3", day_of, over_bills(y, x, bills), new, old)
    return [*forecast_test("F3", day_of, loss(kal), loss(ols["slope"])),
            windows("F3", day_of, {w: loss(f["slope"]) for w, f in fixed.items()}, loss(kal)),
            memories("F3", choice, use), *records], [job]  # fmt: skip


def over_bills(y: np.ndarray, x: np.ndarray, bills: np.ndarray) -> np.ndarray:
    """Both legs' returns over bills, in the column order of :func:`book`.

    Args:
        y: The first legs' returns, T by N.
        x: The second legs'.
        bills: The bills' daily return.

    Returns:
        T by 2N returns.
    """
    return np.stack([y, x], axis=2).reshape(len(y), -1) - bills[:, None]


def variances(day_of: Sequence[date], y: np.ndarray, realised: np.ndarray,
              bills: np.ndarray) -> Study:  # fmt: skip
    """F4 and S4: the funds' variance forecasts, and the volatility-managed funds.

    Args:
        day_of: The trading days.
        y: Each fund's daily return, T by N.
        realised: Each fund's Parkinson variance on each day, NaN where it has none.
        bills: The bills' daily return.

    Returns:
        The records, and the Sharpe test's job.
    """
    new, old, past = (np.full(y.shape, np.nan) for _ in range(3))
    for j in range(y.shape[1]):
        start = int(np.argmax(np.isfinite(realised[:, j])))
        v = realised[start:, j]
        known = [None if math.isnan(x) else float(x) for x in v]
        made = har.variance(known, cf.BURN)
        for i in range(cf.BURN, len(v) - 1):
            month = v[i - cf.MONTH + 1 : i + 1]
            if (f := made[i]) is not None and np.isfinite(month).all():
                new[start + i + 1, j], old[start + i + 1, j] = f, month.mean()
                past[start + i + 1, j] = np.nanmean(v[: i + 1])
    loss = [gm.qlike(realised, f) for f in (new, old)]
    count = np.maximum(1, np.isfinite(new).sum(axis=1))[:, None]
    over = y - bills[:, None]
    records, job = arms("S4", day_of, over, cf.variance_weights(new, past) / count,
                        cf.variance_weights(old, past) / count)  # fmt: skip
    return [*forecast_test("F4", day_of, *loss), *records], [job]


def football(divisions: dict[str, list[tuple[str, str, str, str, float]]]) -> list[dict[str, Any]]:
    """F5: the goal difference of each match, from raw and from shrunk ratings.

    Args:
        divisions: Each division's matches, as :func:`cf.goal_forecasts` reads them.

    Returns:
        The records, with the gain by the matches played.
    """
    found: list[tuple[str, int, float, float, float | None]] = []
    for rows in divisions.values():
        f = cf.goal_forecasts(rows, LEAST)
        found += zip(*(f[k] for k in ("date", "played", "shrunk", "raw",
                                      "prior")), strict=True)  # fmt: skip
    found.sort(key=lambda r: r[0])
    by_day: dict[str, list[int]] = {}
    for i, r in enumerate(found):
        by_day.setdefault(r[0], []).append(i)
    new, old = (np.array([r[k] for r in found]) for k in (2, 3))
    days = [date.fromisoformat(d) for d in by_day]
    means = [np.array([[v[i].mean()] for i in by_day.values()]) for v in (new, old)]
    test, years = forecast_test("F5", days, *means)
    test["rows"] = len(found)
    played = np.array([r[1] for r in found])
    bins = [(a, b) for a, b in ((5, 9), (10, 14), (15, 19), (20, 29), (30, 60))
            if ((played >= a) & (played <= b)).any()]  # fmt: skip
    prior = [r[4] for r in found if r[4] is not None]
    return [test, years,
            {"kind": "played", "test": "F5", "bins": [f"{a}-{b}" for a, b in bins],
             "gain": [100 * (1 - new[(p := (played >= a) & (played <= b))].mean() / old[p].mean())
                      for a, b in bins],
             "rows": [int(((played >= a) & (played <= b)).sum()) for a, b in bins]},
            {"kind": "shrinkage", "test": "F5", "prior": float(np.median(prior)),
             "none": 1 - len(prior) / len(found)}]  # fmt: skip


def study(name: str) -> Study:  # pragma: no cover (local store)
    """One part of the study, with its data.

    Args:
        name: "betas", "pairs", "variances" or "football".

    Returns:
        The part's records and jobs.
    """
    if name == "football":
        matches = data.load_matches()
        sample = {"kind": "sample", "part": name, "divisions": sorted(matches),
                  "matches": sum(map(len, matches.values()))}  # fmt: skip
        return [sample, *football(matches)], []
    if name == "betas":
        have, absent = data.stocks()
        records, jobs = data.market_study(
            data.STOCKS, ["SPY", *have], lambda d, _, r, __, b: betas(d, r[:, 1:], r[:, 0], b)
        )
        return [{"kind": "sample", "part": name, "stocks": len(have), "absent": absent},
                *records], jobs  # fmt: skip
    if name == "pairs":
        return data.market_study(data.FUNDS, *data.pair_columns(pairs))
    return data.market_study(data.FUNDS, data.ETFS, lambda d, _, r, v, b: variances(d, r, v, b))


def verdict(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Holm's correction over the nine tests.

    Args:
        records: The tests' records.

    Returns:
        The record, with each test's p-value and whether it rejects.
    """
    p = {r["test"]: r["p"] for r in records if r["kind"] in ("forecast", "sharpe")}
    return {"kind": "verdict", "p": p, "holm": gm.holm(p), "alpha": gm.ALPHA}


def main() -> None:  # pragma: no cover (local store)
    """Register the nine tests, run them side by side, and write the records."""
    from claims import agent_id

    from open_familyoffice.evaluation.trials import Ledger

    trials = Ledger(LEDGER).add_all(FAMILY, [{"test": k, "what": v} for k, v in TESTS.items()],
                                    datetime.now(UTC), agent=agent_id())  # fmt: skip
    records: list[dict[str, Any]] = [
        {"kind": "ledger", "family": FAMILY, "numbers": [t.number for t in trials]}]  # fmt: skip
    with ProcessPoolExecutor(8) as pool:
        parts = list(pool.map(study, ("betas", "pairs", "variances", "football")))
        for found, _ in parts:
            records += found
        records += pool.map(sharpe_line, [j for _, jobs in parts for j in jobs])
    records.append(verdict(records))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in records),
                   encoding="utf-8")  # fmt: skip
    for r in records:
        if r["kind"] not in ("years", "shape"):
            print(json.dumps(r, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover
    main()
