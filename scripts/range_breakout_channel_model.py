"""Pure measures and policies for the paper on ``crypto-range-breakout-channel`` (#2963).

``scripts/range_breakout_channel_study.py`` runs the harness and passes target weights and daily
returns to these functions. Every function here reads plain Python lists and mappings so unit
tests can exercise all branches without touching the local backtest cache.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.costs import cash
from open_familyoffice.evaluation.one_over_n import listed
from open_familyoffice.evaluation.stats import metrics

Weights = dict[str, float]
Policy = Callable[[datetime, dict[str, float]], dict[str, float]]
ANN = 365.0


def channel_signal(closes: Sequence[float], channel: int, smooth: int) -> list[bool | None]:
    """Smoothed normalized Donchian channel breakout indicator for one price series.

    Args:
        closes: Daily close prices in chronological order.
        channel: Lookback window ``N`` for the Donchian high and low.
        smooth: Trailing mean window ``S`` applied to the normalized position.

    Returns:
        Boolean indicator per bar, or ``None`` where undefined.
    """
    raw: list[float | None] = []
    for i, p in enumerate(closes):
        if i + 1 < channel:
            raw.append(None)
            continue
        win = closes[i + 1 - channel : i + 1]
        lo, hi = min(win), max(win)
        raw.append(None if hi <= lo else ((p - lo) - (hi - p)) / (hi - lo))
    out: list[bool | None] = []
    for i in range(len(closes)):
        if i + 1 < smooth:
            out.append(None)
            continue
        vals = raw[i + 1 - smooth : i + 1]
        if any(v is None for v in vals):
            out.append(None)
        else:
            out.append(statistics.fmean(v for v in vals if v is not None) > 0.0)
    return out


def parent_signal(closes: Sequence[float], channel: int = 60, hold: int = 10) -> list[bool | None]:
    """Parent rule ``crypto-range-breakout`` indicator: high of last ``channel`` in last ``hold``.

    Args:
        closes: Daily close prices in chronological order.
        channel: Lookback window for the channel high.
        hold: Post-high holding window.

    Returns:
        Boolean indicator per bar, or ``None`` during warm-up.
    """
    out: list[bool | None] = []
    for i in range(len(closes)):
        if i + 1 < channel:
            out.append(None)
            continue
        high_all = max(closes[i + 1 - channel : i + 1])
        high_recent = max(closes[i + 1 - hold : i + 1])
        out.append(high_recent >= high_all)
    return out


def spells(active: Sequence[bool]) -> list[tuple[bool, int]]:
    """Run-length encode a boolean signal sequence into ``(state, length)`` spells.

    Args:
        active: Chronological boolean states.

    Returns:
        Consecutive ``(state, length)`` pairs whose lengths sum to ``len(active)``.
    """
    if not active:
        return []
    out: list[tuple[bool, int]] = []
    cur, count = active[0], 1
    for flag in active[1:]:
        if flag == cur:
            count += 1
        else:
            out.append((cur, count))
            cur, count = flag, 1
    out.append((cur, count))
    return out


def shuffle_spells(active: Sequence[bool], draws: int, seed: int) -> list[list[bool]]:
    """Generate spell-preserving random gates for one boolean signal sequence.

    Args:
        active: Observed boolean signal sequence.
        draws: Number of random gates to produce.
        seed: Seed for the pseudo-random generator.

    Returns:
        List of ``draws`` boolean lists, each of length ``len(active)``.
    """
    blocks = spells(active)
    if not blocks:
        return [[] for _ in range(draws)]
    even_state = blocks[0][0]
    even_lens = [length for idx, (_, length) in enumerate(blocks) if idx % 2 == 0]
    odd_lens = [length for idx, (_, length) in enumerate(blocks) if idx % 2 == 1]
    rng = random.Random(seed)
    out: list[list[bool]] = []
    for _ in range(draws):
        e, o = list(even_lens), list(odd_lens)
        rng.shuffle(e)
        rng.shuffle(o)
        # When both states have equal block counts, randomize which state starts so neither leads.
        flip_start = len(e) == len(o) and rng.random() < 0.5
        first_state = (not even_state) if flip_start else even_state
        first_lens, second_lens = (o, e) if flip_start else (e, o)
        seq: list[bool] = []
        for idx in range(len(blocks)):
            state = first_state if idx % 2 == 0 else (not first_state)
            length = first_lens[idx // 2] if idx % 2 == 0 else second_lens[idx // 2]
            seq.extend([state] * length)
        out.append(seq)
    return out


def circular_shifts(length: int, count: int) -> list[int]:
    """Return ``count`` evenly spaced non-zero circular shift offsets in ``1 .. length - 1``.

    Args:
        length: Total number of bars in the series.
        count: Desired number of shifts (capped at ``length - 1``).

    Returns:
        Strictly increasing positive integer shift offsets.
    """
    if length <= 1 or count <= 0:
        return []
    k = min(count, length - 1)
    step = length / (k + 1)
    return sorted({max(1, min(length - 1, round(step * (i + 1)))) for i in range(k)})


def apply_shift(seq: Sequence[bool], offset: int) -> list[bool]:
    """Circularly shift ``seq`` forward by ``offset`` positions.

    Args:
        seq: Input boolean sequence.
        offset: Positive shift offset.

    Returns:
        Shifted boolean list of the same length.
    """
    n = len(seq)
    if n == 0:
        return []
    k = offset % n
    return list(seq[-k:]) + list(seq[:-k]) if k else list(seq)


def weights_from_signals(
    times: Sequence[str],
    signals: Mapping[str, Sequence[bool]],
    *,
    cap: float | None = 0.5,
    invert: bool = False,
) -> dict[str, Weights]:
    """Build daily target weights from per-coin boolean signals.

    Args:
        times: ISO 8601 timestamps for each decision bar.
        signals: Mapping from ticker to boolean sequence aligned with ``times``.
        cap: Maximum weight per qualifying ticker, or ``None`` for uncapped equal weights.
        invert: When ``True``, hold a ticker when its signal is ``False``.

    Returns:
        Mapping from ISO timestamp to target weights dict.
    """
    tickers = list(signals)
    out: dict[str, Weights] = {}
    for i, t in enumerate(times):
        held = [k for k in tickers if (not signals[k][i] if invert else signals[k][i])]
        if not held:
            out[t] = {}
        else:
            raw_w = 1.0 / len(held)
            w = min(raw_w, cap) if cap is not None else raw_w
            out[t] = dict.fromkeys(held, w)
    return out


def no_drift_policy(
    times: Sequence[str], signals: Mapping[str, Sequence[bool]], cap: float = 0.5
) -> Policy:
    """Policy that trades only when the active set changes and lets weights drift otherwise.

    Args:
        times: Decision timestamps in chronological order.
        signals: Per-ticker boolean active flags aligned with ``times``.
        cap: Target weight per active ticker on signal-change days.
    """
    active_at = {
        t: frozenset(k for k, seq in signals.items() if seq[i]) for i, t in enumerate(times)
    }
    prev: list[frozenset[str] | None] = [None]

    # Only rebalance on entry/exit days; otherwise pass through drifted weights untouched.
    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Return target weights on flip days and drifted weights on unchanged days.

        Args:
            now: Decision timestamp.
            drifted: Weights drifted to ``now``.
        """
        cur = active_at.get(now.isoformat(), frozenset())
        if prev[0] is not None and cur == prev[0]:
            return dict(drifted)
        prev[0] = cur
        if not cur:
            return {}
        return dict.fromkeys(sorted(cur), min(1.0 / len(cur), cap))

    return policy


def scaled_quarterly_equal(tickers: Sequence[str], scale: float, m: Any = None) -> Policy:
    """Quarterly-rebalanced equal-weight policy at total risky weight ``scale``, rest in bills.

    Args:
        tickers: Universe of tickers.
        scale: Total risky weight in ``(0, 1]``.
        m: Market object with ``closes`` mapping, or ``None``.
    """
    bought: set[str] = set()
    last_quarter: list[tuple[int, int] | None] = [None]

    # Rebalance only when a new quarter starts or a newly listed ticker enters the universe.
    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Reset to ``scale / len(listed)`` on quarter starts or new listings, else drift.

        Args:
            now: Decision timestamp.
            drifted: Weights drifted to ``now``.
        """
        quarter = (now.year, (now.month - 1) // 3)
        priced = (t for t in tickers if m is None or now in m.closes[t])
        if drifted and last_quarter[0] == quarter and bought.issuperset(priced):
            return dict(drifted)
        if not drifted:
            bought.clear()
        held = listed(tickers, m, now)
        bought.update(held)
        last_quarter[0] = quarter
        return dict.fromkeys(held, scale / len(held))

    return policy


def scale_with_bills(returns: Sequence[float], bills: Sequence[float], scale: float) -> list[float]:
    """Blend ``returns`` with ``bills`` at constant weight ``scale``.

    Args:
        returns: Daily benchmark returns.
        bills: Daily Treasury bill returns.
        scale: Risky exposure weight.
    """
    return [b + scale * (r - b) for r, b in zip(returns, bills, strict=True)]


def scaled_daily_equal(tickers: Sequence[str], scale: float, m: Any = None) -> Policy:
    """Daily-rebalanced equal-weight policy at total risky weight ``scale``, rest in bills.

    Args:
        tickers: Universe of tickers.
        scale: Total risky weight in ``(0, 1]``.
        m: Market object with ``closes`` mapping, or ``None``.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Reset each listed ticker to ``scale / len(listed)`` every bar.

        Args:
            now: Decision timestamp.
            _drifted: Ignored drifted weights.
        """
        held = listed(tickers, m, now)
        return dict.fromkeys(held, scale / len(held))

    return policy


def newey_west_t(values: Sequence[float], lags: int = 5) -> float:
    """One-sample Newey-West HAC t-statistic for the mean of ``values`` against zero.

    Args:
        values: Chronological observations.
        lags: Bartlett kernel truncation lag.

    Returns:
        HAC t-statistic, or ``0.0`` when variance is zero or fewer than two observations exist.
    """
    n = len(values)
    if n < 2:
        return 0.0
    mean = statistics.fmean(values)
    centered = [v - mean for v in values]
    var = math.fsum(c * c for c in centered) / n
    max_lag = min(lags, n - 1)
    for lag in range(1, max_lag + 1):
        weight = 1.0 - lag / (max_lag + 1)
        cov = math.fsum(centered[i] * centered[i - lag] for i in range(lag, n)) / n
        var += 2.0 * weight * cov
    return 0.0 if var <= 1e-24 else mean / math.sqrt(var / n)


def _cond_sharpe(excess: Sequence[float], scale: float) -> float:
    """Annualised Sharpe ratio of a conditional excess-return slice.

    Args:
        excess: Conditional daily excess returns.
        scale: Annualisation factor ``sqrt(ann)``.

    Returns:
        Annualised Sharpe ratio, or ``0.0`` when variance is zero or fewer than two days exist.
    """
    if len(excess) <= 1:
        return 0.0
    sd = statistics.stdev(excess)
    return (statistics.fmean(excess) / sd) * scale if sd > 0.0 else 0.0


def coin_signal_stats(
    returns: Sequence[float],
    active: Sequence[bool],
    bills: Sequence[float],
    *,
    ann: float = ANN,
) -> dict[str, Any]:
    """Pre-cost signal diagnostics for one coin: ON vs OFF returns, spells, and gross sleeve.

    Args:
        returns: Daily simple returns of the coin on days it is listed.
        active: Boolean signal governing each day's return.
        bills: Daily Treasury bill returns on the same days.
        ann: Annualisation factor (365 for daily crypto).

    Returns:
        Dictionary of ON/OFF means, Welch t, Newey-West t, conditional Sharpes, hit rates,
        flip counts, mean spell lengths, gross sleeve Sharpe, and buy-and-hold Sharpe.
    """
    on = [r for r, a in zip(returns, active, strict=True) if a]
    off = [r for r, a in zip(returns, active, strict=True) if not a]
    on_ex = [r - b for r, b, a in zip(returns, bills, active, strict=True) if a]
    off_ex = [r - b for r, b, a in zip(returns, bills, active, strict=True) if not a]
    sleeve = [r if a else b for r, b, a in zip(returns, bills, active, strict=True)]
    blocks = spells(active)
    on_sp = [n for s, n in blocks if s]
    off_sp = [n for s, n in blocks if not s]
    on_m, off_m = (statistics.fmean(on) if on else 0.0), (statistics.fmean(off) if off else 0.0)
    gap, welch_t = on_m - off_m, 0.0
    if len(on) > 1 and len(off) > 1:
        se = math.sqrt(statistics.variance(on) / len(on) + statistics.variance(off) / len(off))
        welch_t = gap / se if se > 0.0 else 0.0
    scale = math.sqrt(ann)
    return {
        "n_total": len(returns), "n_on": len(on), "n_off": len(off),
        "share_on": len(on) / len(returns) if returns else 0.0,
        "on_mean": on_m, "off_mean": off_m, "gap": gap, "welch_t": welch_t,
        "on_nw5_t": newey_west_t(on, 5), "on_nw15_t": newey_west_t(on, 15),
        "off_nw5_t": newey_west_t(off, 5),
        "on_hit_rate": sum(r > 0 for r in on) / len(on) if on else 0.0,
        "off_hit_rate": sum(r > 0 for r in off) / len(off) if off else 0.0,
        "on_cond_sharpe": _cond_sharpe(on_ex, scale),
        "off_cond_sharpe": _cond_sharpe(off_ex, scale),
        "flips": max(0, len(blocks) - 1),
        "mean_on_spell": statistics.fmean(on_sp) if on_sp else 0.0,
        "mean_off_spell": statistics.fmean(off_sp) if off_sp else 0.0,
        "sleeve_sharpe": cash.excess_sharpe(sleeve, bills).value * scale,
        "coin_sharpe": cash.excess_sharpe(returns, bills).value * scale,
    }  # fmt: skip


def calendar_years(
    times: Sequence[str],
    runs: Mapping[str, Sequence[float]],
    bills: Sequence[float],
    exposures: Mapping[str, Sequence[float]] | None = None,
    *,
    ann: float = ANN,
) -> list[dict[str, Any]]:
    """Compute per-calendar-year return, Sharpe over bills, drawdown, and mean exposure.

    Args:
        times: Period ISO timestamps, aligned with each run's returns.
        runs: Mapping from run name to daily returns.
        bills: Daily bill returns.
        exposures: Optional mapping from run name to daily gross exposure.
        ann: Annualisation factor.

    Returns:
        One dictionary per calendar year present in ``times``.
    """
    scale = math.sqrt(ann)
    out: list[dict[str, Any]] = []
    for yr in sorted({t[:4] for t in times}):
        idx = [i for i, t in enumerate(times) if t[:4] == yr]
        bs = [bills[i] for i in idx]
        row: dict[str, Any] = {"year": yr, "days": len(idx), "runs": {}}
        for name, rets in runs.items():
            rs = [rets[i] for i in idx]
            entry: dict[str, float] = {
                "total": math.prod(1.0 + r for r in rs) - 1.0,
                "excess_sharpe": cash.excess_sharpe(rs, bs).value * scale if len(rs) > 1 else 0.0,
                "max_dd": metrics.max_drawdown(rs),
            }
            if exposures and name in exposures:
                entry["exposure"] = statistics.fmean(exposures[name][i] for i in idx)
            row["runs"][name] = entry
        out.append(row)
    return out


def leave_one_year_out(
    times: Sequence[str],
    a: Sequence[float],
    b: Sequence[float],
    bills: Sequence[float],
    *,
    ann: float = ANN,
) -> list[dict[str, Any]]:
    """Compute the Sharpe ratio gap ``SR(a) - SR(b)`` when omitting each calendar year in turn.

    Args:
        times: Period ISO timestamps.
        a: First run's daily returns.
        b: Second run's daily returns.
        bills: Daily bill returns.
        ann: Annualisation factor.

    Returns:
        One dictionary per omitted year with ``omit``, ``sharpe_a``, ``sharpe_b``, and ``gap``.
    """
    scale = math.sqrt(ann)
    out: list[dict[str, Any]] = []
    for yr in sorted({t[:4] for t in times}):
        idx = [i for i, t in enumerate(times) if t[:4] != yr]
        sa = cash.excess_sharpe([a[i] for i in idx], [bills[i] for i in idx]).value * scale
        sb = cash.excess_sharpe([b[i] for i in idx], [bills[i] for i in idx]).value * scale
        out.append({"omit": yr, "sharpe_a": sa, "sharpe_b": sb, "gap": sa - sb})
    return out


def scale_to_volatility(
    returns: Sequence[float],
    bills: Sequence[float],
    target_vol: float,
    *,
    ann: float = ANN,
) -> tuple[float, list[float]]:
    """Scale ``returns`` against ``bills`` by a constant factor to match ``target_vol``.

    Args:
        returns: Daily benchmark returns.
        bills: Daily Treasury bill returns.
        target_vol: Desired annualised volatility.
        ann: Annualisation factor.

    Returns:
        ``(scale, scaled_returns)`` where ``scaled_returns[i] = b + scale * (r - b)``.
    """
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    base_vol = statistics.stdev(excess) * math.sqrt(ann)
    factor = target_vol / base_vol if base_vol > 0.0 else 0.0
    return factor, scale_with_bills(returns, bills, factor)
