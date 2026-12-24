"""Exploratory checks of #3787's nine tests, chosen after their results were read.

None of these is a test of the plan, so none has a p-value that counts. They ask why each
result came out as it did:

- **Hedge ratios.** F3's fixed window fits log prices, but its error is of returns. So the same
  window on returns, and a hedge ratio of 1, are scored too.
- **Pairs.** The filter chose its shortest memory on every day. So the rule runs on a 21-day and
  a 63-day window, with one more day before each trade, and in two halves.
- **Betting against beta.** Each arm's own market beta, and its Sharpe ratio without it.
- **Variance.** Fixed windows of 5, 10 and 66 days beside the 22-day one.
- **Goal difference.** A fixed prior weight of 14 matches, as
  ``football_shrunk_goal_difference_table`` uses.

It writes ``papers/causal-filters/results-followup.jsonl``:

    uv run python scripts/causal_filters_followup.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import causal_filters_data as data  # noqa: E402
import causal_filters_model as cf  # noqa: E402
import causal_filters_study as study  # noqa: E402
import gdelt_volume_model as gm  # noqa: E402

from open_familyoffice.filters import har  # noqa: E402

OUT = study.OUT.with_name("results-followup.jsonl")
SHORT = 21  # the shortest window, the length of the filter's shortest memory
SPANS = (5, 10, 22, 66)  # the fixed windows of the variance, in days
PRIOR = 14.0  # the fixed prior weight, in matches
Records = list[dict[str, Any]]


def hedges(day_of: Sequence[date], y: np.ndarray, x: np.ndarray, bills: np.ndarray) -> Records:
    """The pairs' other hedge ratios, and the pairs rule on other spreads.

    Args:
        day_of: The trading days.
        y: Each pair's first leg's daily return, T by N.
        x: The second leg's.
        bills: The bills' daily return.

    Returns:
        The mean hedging errors, and one record for each variant of the rule.
    """
    y, x, a, b = study.legs(y, x)
    use = cf.ready(y)
    levels = {w: cf.rolling_beta(a, b, w) for w in (SHORT, 63, cf.WINDOW)}
    path, _ = cf.kalman_path(a, b, 1.0, drift_intercept=True)
    on_returns, _ = cf.kalman_path(y, x, 1.0, drift_intercept=False)
    ratio = {"filter on prices": path.coefficients[:, :, 1],
             "252-day window on prices": levels[cf.WINDOW]["slope"],
             "21-day window on prices": levels[SHORT]["slope"],
             "filter on returns": on_returns.coefficients[:, :, 1],
             "252-day window on returns": cf.rolling_beta(y, x, cf.WINDOW)["slope"],
             "ratio of 1": np.ones(y.shape)}  # fmt: skip
    loss = {k: np.where(use, (y - h * x) ** 2, np.nan) for k, h in ratio.items()}
    mean = {k: float(study.daily(day_of, v)[1].mean()) for k, v in loss.items()}
    out: Records = [{"kind": "hedges", "error": mean}]
    over = study.over_bills(y, x, bills)
    spread = {"filter": (cf.surprise(a, path), path.coefficients[:, :, 1]),
              **{f"{w}-day window": (cf.residual(a, b, f), f["slope"])
                 for w, f in levels.items()}}  # fmt: skip
    first = int(np.argmax(use.any(axis=1))) + 1
    half = (first + len(y)) // 2
    for name, (z, hedge) in spread.items():
        for delay in (1, 2):
            w = study.book(z, hedge, use, delay)
            row: dict[str, Any] = {"kind": "pairs", "spread": name, "delay": delay}
            for part, keep in (("all", slice(first, None)), ("first half", slice(first, half)),
                               ("second half", slice(half, None))):  # fmt: skip
                row[part] = study.sharpe(cf.net(w, over)[keep])
            traded = np.abs(np.diff(w, axis=0)).sum()
            row["break_even"] = float(1e4 * cf.net(w, over, cost=0.0).sum() / traded)
            row["exposure"] = float(np.abs(w[first:]).sum(axis=1).mean())
            out.append(row)
    return [*out, {"kind": "halves", "second_from": day_of[half].isoformat()}]


def neutral(
    day_of: Sequence[date], y: np.ndarray, market: np.ndarray, bills: np.ndarray
) -> Records:
    """Each betting-against-beta arm's market beta, and its Sharpe ratio without it.

    Args:
        day_of: The trading days.
        y: Each stock's daily return, T by N.
        market: The market's daily return.
        bills: The bills' daily return.

    Returns:
        One record for each arm.
    """
    x, use = np.repeat(market[:, None], y.shape[1], axis=1), cf.ready_before(y)
    fit = cf.rolling_beta(y, x, cf.WINDOW)
    arms = {"252-day beta": fit["slope"],
            "filter": cf.kalman_path(y, x, 1.0, drift_intercept=False)[0].coefficients[:, :, 1],
            "shrunk beta": cf.shrunk_betas(fit["slope"], fit["error"])[0]}  # fmt: skip
    month = study.month_starts(day_of)
    out = []
    for name, beta in arms.items():
        w = cf.beta_weights(beta, use & np.isfinite(beta), month)
        keep = slice(int(np.argmax(np.abs(w).sum(axis=1) > 0)), None)
        r, m = cf.net(w, y - bills[:, None])[keep], (market - bills)[keep]
        own = float(np.cov(r, m, ddof=0)[0, 1] / m.var())
        rest = r - own * m
        out.append({"kind": "neutral", "beta": name, "market_beta": own,
                    "alpha": float(rest.mean() * study.YEAR), "alpha_sharpe": study.sharpe(rest),
                    "alpha_t": float(rest.mean() / rest.std() * math.sqrt(len(rest)))})  # fmt: skip
    return out


def spans(day_of: Sequence[date], realised: np.ndarray) -> Records:
    """QLIKE of the HAR forecast and of each fixed window's mean, on the same days.

    Args:
        day_of: The trading days.
        realised: Each fund's variance on each day, T by N.

    Returns:
        One record.
    """
    made = {k: np.full(realised.shape, np.nan) for k in ("har", *SPANS)}
    for j in range(realised.shape[1]):
        start = int(np.argmax(np.isfinite(realised[:, j])))
        v = realised[start:, j]
        found = har.variance([None if math.isnan(q) else float(q) for q in v], cf.BURN)
        for i in range(cf.BURN, len(v) - 1):
            longest = v[i - max(SPANS) + 1 : i + 1]
            if (f := found[i]) is not None and np.isfinite(longest).all():
                made["har"][start + i + 1, j] = f
                for span in SPANS:
                    made[span][start + i + 1, j] = longest[-span:].mean()
    loss = {str(k): float(study.daily(day_of, gm.qlike(realised, f))[1].mean())
            for k, f in made.items()}  # fmt: skip
    return [{"kind": "spans", "qlike": loss}]


def priors(divisions: dict[str, list[tuple[str, str, str, str, float]]]) -> Records:
    """The goal difference's error with a fixed prior weight, beside the estimated one.

    Args:
        divisions: Each division's matches.

    Returns:
        One record, with each rating's mean squared error a match.
    """
    mine, fixed = ([cf.goal_forecasts(rows, study.LEAST, f) for rows in divisions.values()]
                   for f in (None, PRIOR))  # fmt: skip

    def mean(found: list[dict[str, list]], key: str) -> float:
        """The mean error a match.

        Args:
            found: Each division's forecasts.
            key: "raw" or "shrunk".

        Returns:
            The mean.
        """
        return float(np.mean([e for f in found for e in f[key]]))

    return [{"kind": "priors", "raw": mean(mine, "raw"), "estimated": mean(mine, "shrunk"),
             "fixed": mean(fixed, "shrunk")}]  # fmt: skip


def part(name: str) -> Records:  # pragma: no cover (local store)
    """One check, with its data.

    Args:
        name: "hedges", "neutral", "spans" or "priors".

    Returns:
        The check's records.
    """
    if name == "priors":
        return priors(data.load_matches())
    if name == "neutral":
        have = data.stocks()[0]
        run = lambda d, _, r, __, b: (neutral(d, r[:, 1:], r[:, 0], b), [])  # noqa: E731
        return data.market_study(data.STOCKS, ["SPY", *have], run)[0]
    if name == "spans":
        run = lambda d, _, __, v, ___: (spans(d, v), [])  # noqa: E731
        return data.market_study(data.FUNDS, data.ETFS, run)[0]
    return data.market_study(data.FUNDS, *data.pair_columns(hedges))[0]


def main() -> None:  # pragma: no cover (local store)
    """Run the checks side by side, and write their records."""
    with ProcessPoolExecutor(4) as pool:
        found = [r for p in pool.map(part, ("hedges", "neutral", "spans", "priors")) for r in p]
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in found), encoding="utf-8")
    for r in found:
        print(json.dumps(r, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover
    main()
