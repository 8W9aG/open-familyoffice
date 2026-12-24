"""The nulls and the paper-trade length of the paper on ``polymarket-btc-monthly-taker-flow-fade``.

A null buys the markets that the rule could have bought, on random eligible days, priced at
the last trade with the fee (#1982). ``scripts/taker_flow_fade_study.py`` runs them.
"""

from __future__ import annotations

import bisect
import random
import statistics
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any

from taker_flow_fade_measures import FEE, REPS, SEED, SHARPE_YEARS, Z_ALPHA, Z_POWER, Position

from open_familyoffice.betting.event_contracts import NO, YES, Contract


def null_draws(pool: Sequence[tuple[str, float, float]], sides: Sequence[str] | None, n: int,
               reps: int = REPS, seed: int = SEED) -> list[float]:  # fmt: skip
    """Returns on each dollar of sets of positions drawn from the eligible market-days.

    Each draw takes ``n`` markets at random, with no market twice. Each market is bought at
    one of its eligible days, at random, at the last yes price with the fee.

    Args:
        pool: (market, yes price, yes payout) of each eligible market-day.
        sides: The side of each of the ``n`` positions, or None for a side at random.
        n: The positions in a draw.
        reps: The draws.
        seed: The seed.

    Returns:
        Each draw's return on each dollar, with equal stakes.
    """
    rng = random.Random(seed)
    by_market: dict[str, list[tuple[float, float]]] = {}
    for market, price, payout in pool:
        by_market.setdefault(market, []).append((price, payout))
    markets = sorted(by_market)
    out = []
    for _ in range(reps):
        total = 0.0
        for k, market in enumerate(rng.sample(markets, n)):
            price, payout = rng.choice(by_market[market])
            side = sides[k] if sides is not None else rng.choice((YES, NO))
            p, paid = (price, payout) if side == YES else (1.0 - price, 1.0 - payout)
            total += paid / (p + FEE(p, 1.0, False)) - 1.0
        out.append(total / n)
    return out


def at_decision(positions: Sequence[Position]) -> float:
    """The rule's mean return on each dollar, priced as the nulls are: at the last yes price.

    Args:
        positions: The settled positions.

    Returns:
        The mean return, with equal stakes.
    """
    out = []
    for p in positions:
        price = p.last if p.side == YES else 1.0 - p.last
        out.append((p.payout or 0.0) / (price + FEE(price, 1.0, False)) - 1.0)
    return statistics.fmean(out)


def summarise(name: str, draws: Sequence[float], seen: float) -> dict[str, Any]:
    """A null's line: its percentiles and the share of draws at or above the rule's.

    Args:
        name: The null's name.
        draws: The draws.
        seen: The rule's value.

    Returns:
        The line, with the draws for the figure.
    """
    s = sorted(draws)
    k = len(s)
    return {"experiment": "null", "null": name, "rule": seen, "size": k,
            "p05": s[int(0.05 * k)], "p50": s[k // 2], "p95": s[int(0.95 * k)],
            "p_value": sum(v >= seen for v in s) / k,
            "values": [round(v, 5) for v in draws]}  # fmt: skip


def paper_trade(returns: Sequence[float], per_year: float, sharpe: float) -> dict[str, Any]:
    """The length of paper trade that the measured edge needs.

    Args:
        returns: Each settled position's return on its cost.
        per_year: The positions a year in the backtest.
        sharpe: The bankroll's Sharpe ratio over bills.

    Returns:
        The positions and years for a one-sided 5% test with 80% power, at the measured mean
        and at half of it, and the years by the paper-trading-length paper's rule.
    """
    mean, sd = statistics.fmean(returns), statistics.stdev(returns)
    need = ((Z_ALPHA + Z_POWER) * sd / mean) ** 2
    return {"experiment": "paper_trade", "mean": mean, "sd": sd, "per_year": per_year,
            "positions": need, "years": need / per_year, "positions_half": 4 * need,
            "years_half": 4 * need / per_year, "sharpe": sharpe,
            "sharpe_years": SHARPE_YEARS / sharpe**2,
            "sharpe_years_half": SHARPE_YEARS / (sharpe / 2) ** 2}  # fmt: skip


def eligible(contracts: Sequence[Contract], params: Mapping[str, Any],
             at: datetime) -> list[tuple[str, float, float]]:  # fmt: skip
    """Each market-day on which the rule could trade, whatever the flow.

    A market-day is eligible when the market is open and closes within the window. It also
    needs the volume over the lookback, a last yes price in the band, and a payout.

    Args:
        contracts: The contracts, with their trades and payouts.
        params: The rule's ``days_to_close``, ``lookback``, ``min_volume``, ``low`` and ``high``.
        at: The end of the run.

    Returns:
        (market, last yes price, yes payout) of each eligible market-day.
    """
    p = params
    window, look = timedelta(days=p["days_to_close"]), timedelta(days=p["lookback"])
    pool = []
    first = min(c.opened for c in contracts)
    day = datetime(first.year, first.month, first.day, tzinfo=UTC) + timedelta(days=1)
    while day <= at:
        for c in contracts:
            if c.payout is None or not c.opened <= day < c.closes or c.closes - day > window:
                continue
            end = bisect.bisect_right(c.times, day)
            if not end:
                continue
            begin = bisect.bisect_right(c.times, day - look)
            volume = sum(t.size for t in c.trades[begin:end])
            last = c.trades[end - 1].price
            if volume >= p["min_volume"] and p["low"] <= last <= p["high"]:
                pool.append((c.market, last, c.payout))
        day += timedelta(days=1)
    return pool
