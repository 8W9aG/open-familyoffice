"""Trade-date returns and filing-delay decay for Congress stock trades (#1766).

``papers/congress-trades`` measures returns from the day after a report's filing. That entry
is tradable. This module adds trade-date returns (not tradable, an upper bound) and
intermediate entries between the trade and the filing. It also fits post-filing returns
against filing delay and compares prompt filings with slower ones.

It reuses :mod:`congress_buys` for the panel, cost model, weights and clustering. The
pre-registered filing-date code stays untouched.
"""

from __future__ import annotations

import bisect
import math
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from functools import partial

import congress_buys as cb
import numpy as np

from open_familyoffice.data.filings.congress import Trade

LAST = "2026-11-29"  # the paper's last filing day, matching congress_matched_run.py
MAX_DELAY = 400  # plausible calendar-day gap, matching congress_buys.delay
STOCK_ACT_LIMIT = 45  # statutory filing deadline in calendar days
FRACTIONS = (0.0, 0.25, 0.5, 0.75, 1.0)  # fractional progress from trade to filing
LAGS = (0, 5, 10, 15, 20, 30, 45)  # fixed calendar-day lags after the trade date
BUCKETS = (
    ("0-7", 0, 7),
    ("8-15", 8, 15),
    ("16-30", 16, 30),
    ("31-45", 31, 45),
    ("46-400", 46, 400),
)
# The result row kinds owned by this follow-up in papers/congress-trades/results.jsonl.
KINDS = (
    "decay-sample",
    "decay-trade",
    "decay-chamber",
    "decay-prefiling",
    "decay-fraction",
    "decay-lag",
    "decay-path",
    "decay-regression",
    "decay-buckets",
    "decay-prompt",
)


@dataclass(frozen=True)
class DatedEvent:
    """One disclosed stock trade with both its trade date and its filing date.

    Attributes:
        ticker: Yahoo's symbol.
        traded: The trade date, ISO 8601.
        filed: The report's filing date, ISO 8601.
        delay: Calendar days from ``traded`` to ``filed``.
        member: The member's name, as filed. Used only to weight, never reported.
        owner: "self", "spouse", "joint", "child" or the Senate's own word.
        side: "buy" or "sell".
        amount: The amount bracket's midpoint, in US dollars.
        chamber: "house" or "senate".
    """

    ticker: str
    traded: str
    filed: str
    delay: int
    member: str
    owner: str
    side: str
    amount: float
    chamber: str


def two_sided(mean: float, se: float) -> float:
    """The two-sided normal p-value for ``mean / se``.

    Args:
        mean: The estimate.
        se: Its standard error.

    Returns:
        P(|Z| >= |mean / se|), or NaN when ``se`` is not positive or finite.
    """
    if not (math.isfinite(se) and se > 0):
        return math.nan
    return math.erfc(abs(mean / se) / math.sqrt(2))


def dated_events(
    trades: Iterable[Trade],
    first: str = cb.FIRST,
    last: str = LAST,
    max_delay: int = MAX_DELAY,
) -> tuple[list[DatedEvent], Counter[str]]:
    """Stock purchases and sales with a plausible trade-to-filing delay.

    Args:
        trades: The kept trades (``congress.kept``).
        first: The first filing date kept.
        last: The last filing date kept.
        max_delay: Maximum plausible calendar-day delay from trade to filing.

    Returns:
        Sorted events and a count of dropped trades by reason.
    """
    out, dropped = [], Counter[str]()
    for t in trades:
        reason = _drop_reason(t, first, last, max_delay)
        if reason is not None:
            dropped[reason] += 1
        else:
            gap = (date.fromisoformat(t.report.filed) - date.fromisoformat(t.traded)).days
            out.append(DatedEvent(cb.symbol(t.ticker), t.traded, t.report.filed, gap,
                                  t.report.member, t.owner, t.side, (t.low + t.high) / 2,
                                  t.report.chamber))  # fmt: skip
    return sorted(out, key=lambda e: (e.filed, e.traded, e.ticker)), dropped


def _drop_reason(t: Trade, first: str, last: str, max_delay: int) -> str | None:
    """Return why ``t`` is excluded, or None when it enters the decay sample.

    Args:
        t: One kept trade.
        first: First filing date kept.
        last: Last filing date kept.
        max_delay: Maximum plausible calendar-day delay.
    """
    if t.kind != "stock":
        return "not a stock"
    if t.side not in ("buy", "sell"):
        return "an exchange"
    if t.report.filed < first:
        return "filed before " + first
    if t.report.filed > last:
        return "filed after " + last
    if not t.ticker.strip():
        return "no ticker"
    gap = (date.fromisoformat(t.report.filed) - date.fromisoformat(t.traded)).days
    if gap < 0:
        return "negative delay"
    if gap > max_delay:
        return f"delay > {max_delay}"
    return None


def trade_entry(p: cb.Panel, traded: str) -> int:
    """The trading-day index on or immediately after ``traded`` (not tradable).

    Args:
        p: The price panel.
        traded: The trade date, ISO 8601.

    Returns:
        Index in ``p.days``, or ``len(p.days)`` when past the end.
    """
    return bisect.bisect_left(p.days, traded)


def lag_entry(p: cb.Panel, traded: str, lag_days: int) -> int:
    """The trading-day index on or after ``traded + lag_days`` calendar days.

    Args:
        p: The price panel.
        traded: The trade date, ISO 8601.
        lag_days: Non-negative calendar-day offset from ``traded``.

    Returns:
        Index in ``p.days``.
    """
    target = (date.fromisoformat(traded) + timedelta(days=lag_days)).isoformat()
    return bisect.bisect_left(p.days, target)


def fraction_entry(p: cb.Panel, traded: str, filed: str, fraction: float) -> int:
    """The trading-day index at ``fraction`` of the gap from trade date to filing entry.

    Args:
        p: The price panel.
        traded: The trade date, ISO 8601.
        filed: The filing date, ISO 8601.
        fraction: Progress in ``[0, 1]`` from trade entry to filing entry.

    Returns:
        Index in ``p.days``.
    """
    t0, t1 = trade_entry(p, traded), p.entry(filed)
    if t1 <= t0:
        return t0
    return t0 + round(fraction * (t1 - t0))


def evaluate(
    returns: cb.Returns,
    chosen: Sequence[DatedEvent],
    start_fn: Callable[[DatedEvent], int],
) -> tuple[list[DatedEvent], np.ndarray]:
    """The events with a finite abnormal return from ``start_fn(e)``, and their returns.

    Args:
        returns: Cached abnormal-return table for one hold and cost setting.
        chosen: The candidate events.
        start_fn: Maps each event to its entry-day index in ``returns.p``.

    Returns:
        Kept events in input order and their abnormal returns.
    """
    kept, out = [], []
    for e in chosen:
        j = returns.column.get(e.ticker)
        r = math.nan if j is None else float(returns.row(start_fn(e))[j])
        if math.isfinite(r):
            kept.append(e)
            out.append(r)
    return kept, np.array(out, dtype=float)


def summarise(
    returns: cb.Returns,
    chosen: Sequence[DatedEvent],
    weight: str,
    start_fn: Callable[[DatedEvent], int],
    cluster_fn: Callable[[DatedEvent], str],
) -> dict[str, float]:
    """Weighted mean, clustered standard error, and normal p-values for one slice.

    Args:
        returns: Abnormal-return table for one hold.
        chosen: Events in the slice.
        weight: One of ``congress_buys.WEIGHTS``.
        start_fn: Entry-day index function.
        cluster_fn: Cluster-label function (trade week or filing week).

    Returns:
        Dict with ``n``, ``mean``, ``se``, ``p`` (one-sided > 0), and ``p_two``.
    """
    kept, r = evaluate(returns, chosen, start_fn)
    if not kept:
        return {"n": 0, "mean": math.nan, "se": math.nan, "p": math.nan, "p_two": math.nan}
    mean, se = cb.clustered(r, cb.weights(kept, weight), [cluster_fn(e) for e in kept])
    p_one = cb.one_sided(mean, se) if math.isfinite(se) and se > 0 else math.nan
    return {"n": len(kept), "mean": mean, "se": se, "p": p_one, "p_two": two_sided(mean, se)}


def prefiling_returns(
    p: cb.Panel,
    chosen: Sequence[DatedEvent],
) -> tuple[list[DatedEvent], np.ndarray]:
    """Gross abnormal return over SPY from trade-date entry to filing-date entry.

    Args:
        p: The price panel.
        chosen: Candidate events.

    Returns:
        Kept events and their pre-filing abnormal returns.
    """
    column = {s: j for j, s in enumerate(p.tickers)}
    kept, out = [], []
    n_days = len(p.days)
    for e in chosen:
        j = column.get(e.ticker)
        if j is None:
            continue
        t0, t1 = trade_entry(p, e.traded), p.entry(e.filed)
        if t0 >= n_days or t1 >= n_days or t1 < t0:
            continue
        entry, leave = float(p.prices[t0, j]), float(p.prices[t1, j])
        if math.isfinite(entry) and math.isfinite(leave):
            r = (leave / entry - 1.0) - float(p.benchmark[t1] / p.benchmark[t0] - 1.0)
            kept.append(e)
            out.append(r)
    return kept, np.array(out, dtype=float)


def _nan_ols(
    n: int,
    clusters: int,
    alpha: float = math.nan,
    beta: float = math.nan,
    r2: float = math.nan,
) -> dict[str, float]:
    """Return an OLS summary with NaN inference fields when estimation is degenerate.

    Args:
        n: Number of observations.
        clusters: Number of distinct clusters.
        alpha: Estimated intercept, if available.
        beta: Estimated slope, if available.
        r2: Coefficient of determination, if available.
    """
    return {"n": n, "clusters": clusters, "alpha": alpha, "se_alpha": math.nan, "beta": beta,
            "se_beta": math.nan, "t": math.nan, "p_two": math.nan, "p_less": math.nan,
            "p_greater": math.nan, "r2": r2}  # fmt: skip


def clustered_ols(y: np.ndarray, x: np.ndarray, groups: Sequence[str]) -> dict[str, float]:
    """Two-parameter OLS ``y = alpha + beta * x`` with CR1 cluster-robust standard errors.

    Args:
        y: Outcome vector.
        x: Single regressor vector.
        groups: Cluster label for each observation.

    Returns:
        Intercept, slope, clustered standard errors, t-statistic, p-values, and R-squared.
    """
    n = len(y)
    if n < 3 or float(np.std(x)) == 0.0:
        return _nan_ols(n, len(set(groups)))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    # Constant outcome has zero slope and no variance, avoiding BLAS roundoff in se_beta.
    if ss_tot == 0.0:
        return _nan_ols(n, len(set(groups)), float(y.mean()), 0.0, 0.0)
    design = np.column_stack([np.ones(n), x])
    xtx_inv = np.linalg.inv(design.T @ design)
    coef = xtx_inv @ (design.T @ y)
    resid = y - design @ coef
    scores: dict[str, np.ndarray] = defaultdict(lambda: np.zeros(2))
    for g, row, u in zip(groups, design, resid, strict=True):
        scores[g] += row * float(u)
    g_count = len(scores)
    r2 = float(1.0 - np.sum(resid**2) / ss_tot)
    if g_count < 2:
        return _nan_ols(n, g_count, float(coef[0]), float(coef[1]), r2)
    meat = sum(np.outer(s, s) for s in scores.values())
    cov = (g_count / (g_count - 1)) * ((n - 1) / (n - 2)) * (xtx_inv @ meat @ xtx_inv)
    se_alpha = math.sqrt(max(float(cov[0, 0]), 0.0))
    se_beta = math.sqrt(max(float(cov[1, 1]), 0.0))
    beta = float(coef[1])
    t_stat = beta / se_beta if se_beta > 0 else math.nan
    return {
        "n": n, "clusters": g_count, "alpha": float(coef[0]), "se_alpha": se_alpha,
        "beta": beta, "se_beta": se_beta, "t": t_stat, "p_two": two_sided(beta, se_beta),
        "p_less": cb.one_sided(-beta, se_beta) if se_beta > 0 else math.nan,
        "p_greater": cb.one_sided(beta, se_beta) if se_beta > 0 else math.nan, "r2": r2,
    }  # fmt: skip


def _start_trade(p: cb.Panel, e: DatedEvent) -> int:
    """Trade-date entry index for ``e``.

    Args:
        p: The price panel.
        e: A dated event.
    """
    return trade_entry(p, e.traded)


def _start_filed(p: cb.Panel, e: DatedEvent) -> int:
    """Filing-date entry index for ``e``.

    Args:
        p: The price panel.
        e: A dated event.
    """
    return p.entry(e.filed)


def _cluster_filed(e: DatedEvent) -> str:
    """Filing-week cluster key for ``e``.

    Args:
        e: A dated event.
    """
    return cb.week(e.filed)


def trade_path(
    p: cb.Panel,
    chosen: Sequence[DatedEvent],
    days: int = cb.PATH_DAYS,
) -> list[float]:
    """Equal-weighted mean gross abnormal return over 0..``days`` trading days from trade date.

    Only events with a finite return at ``days`` count, so every day averages the same events.

    Args:
        p: The price panel.
        chosen: Events to average.
        days: Last trading day in the path.

    Returns:
        Mean abnormal return for each day ``0 .. days``.
    """
    start = partial(_start_trade, p)
    kept, _ = evaluate(cb.Returns(p, days, net=False), chosen, start)
    if not kept:
        return []
    return [float(evaluate(cb.Returns(p, d, net=False), kept, start)[1].mean())
            for d in range(days + 1)]  # fmt: skip


def bucket_split(
    returns: cb.Returns,
    buys: Sequence[DatedEvent],
    buckets: Sequence[tuple[str, int, int]] = BUCKETS,
) -> list[dict]:
    """Equal-weighted post-filing abnormal returns split by calendar-day filing delay.

    Args:
        returns: Post-filing abnormal-return table for one hold.
        buys: Stock purchase events.
        buckets: Sequence of ``(label, lo, hi)`` inclusive calendar-day bounds.

    Returns:
        One summary dict per bucket.
    """
    start = partial(_start_filed, returns.p)
    out = []
    for label, lo, hi in buckets:
        subset = [e for e in buys if lo <= e.delay <= hi]
        stats = summarise(returns, subset, "equal", start, _cluster_filed)
        out.append({"label": label, "lo": lo, "hi": hi, **stats})
    return out


def prompt_test(
    returns: cb.Returns,
    buys: Sequence[DatedEvent],
    cutoff: int,
) -> dict[str, float]:
    """Test whether purchases filed within ``cutoff`` days beat slower filings.

    Uses filing-week-clustered OLS on the indicator ``delay <= cutoff``, so the standard error
    of the difference accounts for filing weeks shared by both groups.

    Args:
        returns: Post-filing abnormal-return table for one hold.
        buys: Stock purchase events.
        cutoff: Inclusive calendar-day threshold separating prompt from slower filings.

    Returns:
        Clustered means for each side, the prompt-minus-slower difference, and p-values.
    """
    start = partial(_start_filed, returns.p)
    kept, r = evaluate(returns, buys, start)
    indicator = np.array([1.0 if e.delay <= cutoff else 0.0 for e in kept], dtype=float)
    fit = clustered_ols(r, indicator, [_cluster_filed(e) for e in kept])
    prompt = summarise(returns, [e for e in kept if e.delay <= cutoff], "equal", start,
                       _cluster_filed)  # fmt: skip
    slower = summarise(returns, [e for e in kept if e.delay > cutoff], "equal", start,
                       _cluster_filed)  # fmt: skip
    return {
        "cutoff": cutoff,
        "prompt": prompt,
        "slower": slower,
        "difference": fit["beta"],
        "se": fit["se_beta"],
        "t": fit["t"],
        "p_two": fit["p_two"],
        "p_greater": fit["p_greater"],
    }
