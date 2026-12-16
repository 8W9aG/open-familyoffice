"""The pure measures of the paper on ``football-price-beats-reference-equal`` (#3173).

``scripts/price_beats_reference_study.py`` replays the portfolio's two sleeves and keeps each bet
as a :class:`Placed`. The functions here summarise the bets and the bankroll's daily returns.
They read no store, so ``tests/test_price_beats_reference_measures.py`` tests them on made-up
bets.
"""

from __future__ import annotations

import math
import random
import statistics
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from flb_portugal_measures import drawdown, profit, summary  # noqa: E402

Z95 = 1.96  # the half width of a 95% interval, in standard errors


@dataclass(frozen=True)
class Placed:
    """One bet of a sleeve, with what the paper reads about it.

    Attributes:
        sleeve: The id of the sleeve's strategy.
        played: The match's date.
        season: The season, such as "2324".
        division: The division, such as "E0".
        outcome: 0 for the home team, 1 for the draw, 2 for the away team.
        odds: The pre-match price, taken.
        book: The bookmaker code of the price, or "Max" for the best of the market.
        won: True when the outcome happened.
        reference: The rule's reference probability of the outcome: Pinnacle's or the
            consensus's, with the margin taken out.
        closing: Shin's closing probability of the outcome, or None with no closing price.
        average: The outcome's average pre-match price, or None.
    """

    sleeve: str
    played: date
    season: str
    division: str
    outcome: int
    odds: float
    book: str
    won: bool
    reference: float
    closing: float | None
    average: float | None

    @property
    def pnl(self) -> float:
        """The profit of one unit staked at the price taken."""
        return profit(self.odds, self.won)

    @property
    def promised(self) -> float:
        """The expected profit of one unit if the reference probability is true."""
        return self.odds * self.reference - 1.0

    @property
    def clv(self) -> float | None:
        """The closing line value: the expected profit of one unit at the closing probability."""
        return None if self.closing is None else self.odds * self.closing - 1.0


def interval(pnls: Sequence[float]) -> dict[str, Any]:
    """:func:`flb_portugal_measures.summary`, with the 95% interval of the mean.

    Args:
        pnls: The profit of each bet, per unit staked.

    Returns:
        ``count``, ``roi``, ``sd``, ``t``, ``low`` and ``high``. The interval is None with
        fewer than 2 bets.
    """
    s = summary(pnls)
    if s["sd"] is None:
        return {**s, "low": None, "high": None}
    half = Z95 * s["sd"] / math.sqrt(s["count"])
    return {**s, "low": s["roi"] - half, "high": s["roi"] + half}


def group(name: str, bets: Sequence[Placed], kind: str = "group") -> dict[str, Any]:
    """A results line for a group of bets: profit, promise, closing line value and price.

    Args:
        name: The group's name.
        bets: Its bets.
        kind: The line's experiment.

    Returns:
        The line, with :func:`interval`'s fields; the share that won; the mean promised edge;
        the mean closing line value and the share of bets with a positive one, over the bets
        with a closing price; and the mean profit of the same bets at the average price.
    """
    closed = [b.clv for b in bets if b.clv is not None]
    averaged = [profit(b.average, b.won) for b in bets if b.average is not None]
    return {"experiment": kind, "group": name, **interval([b.pnl for b in bets]),
            "won_share": statistics.fmean(b.won for b in bets) if bets else None,
            "mean_odds": statistics.fmean(b.odds for b in bets) if bets else None,
            "promised": statistics.fmean(b.promised for b in bets) if bets else None,
            "clv": statistics.fmean(closed) if closed else None,
            "clv_positive": sum(c > 0 for c in closed) / len(closed) if closed else None,
            "closed": len(closed), "average_roi": statistics.fmean(averaged) if averaged else None,
            "averaged": len(averaged)}  # fmt: skip


def band_of(value: float, edges: Sequence[float]) -> int:
    """The index of the band that holds a value.

    Args:
        value: The value.
        edges: The inner edges, in increasing order. Band ``k`` is ``[edges[k-1], edges[k])``.

    Returns:
        The band's index, from 0 to ``len(edges)``.
    """
    return sum(value >= e for e in edges)


def banded(bets: Sequence[Placed], value: Callable[[Placed], float | None],
           edges: Sequence[float], kind: str) -> list[dict[str, Any]]:  # fmt: skip
    """One :func:`group` line for each band of a value that holds a bet.

    Args:
        bets: The bets.
        value: Gives a bet's value, or None to leave the bet out.
        edges: The inner edges of the bands.
        kind: The lines' experiment.

    Returns:
        The lines, each with ``band``, its index, and ``mean``, the mean value in the band.
    """
    lines = []
    for k in range(len(edges) + 1):
        inside = [b for b in bets if (v := value(b)) is not None and band_of(v, edges) == k]
        if inside:
            mean = statistics.fmean(v for b in inside if (v := value(b)) is not None)
            lines.append({**group(f"band {k}", inside, kind), "band": k, "mean": mean})
    return lines


def slope(xs: Sequence[float], ys: Sequence[float]) -> dict[str, Any]:
    """The least-squares slope of ``ys`` on ``xs``, with its standard error.

    Args:
        xs: The regressor, such as each bet's promised edge.
        ys: The response, such as each bet's profit.

    Returns:
        ``slope``, ``se`` and ``intercept``, or None for each with fewer than 3 points or no
        spread in ``xs``.
    """
    n = len(xs)
    if n < 3 or len(set(xs)) < 2:
        return {"slope": None, "se": None, "intercept": None}
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    a = my - b * mx
    resid = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys, strict=True)) / (n - 2)
    return {"slope": b, "se": math.sqrt(resid / sxx), "intercept": a}


def match_days(bets: Sequence[Placed]) -> dict[str, Any]:
    """How the bets fall on match dates.

    Args:
        bets: The bets of every sleeve.

    Returns:
        The dates with a bet; the mean, the median, the 95th percentile and the largest count
        of bets on one date; the share of bets on a date with 20 or more; and the share of
        dates on a Saturday or a Sunday.
    """
    counts = Counter(b.played for b in bets)
    per = sorted(counts.values())
    weekend = sum(d.weekday() >= 5 for d in counts) / len(counts)
    return {"experiment": "match days", "dates": len(per), "mean": statistics.fmean(per),
            "median": statistics.median(per), "p95": per[min(len(per) - 1, int(0.95 * len(per)))],
            "most": per[-1], "busiest": max(counts, key=lambda d: counts[d]).isoformat(),
            "share_20": sum(n for n in per if n >= 20) / len(bets), "weekend": weekend}  # fmt: skip


def episode(times: Sequence[str], returns: Sequence[float]) -> dict[str, Any]:
    """The largest drawdown of a bankroll: its depth, its dates and its length.

    Args:
        times: The ISO times, in order.
        returns: The bankroll's return on each.

    Returns:
        ``depth`` (negative), ``peak``, ``trough`` and ``recovered`` (the first date back at the
        peak, or None), as ISO dates.
    """
    wealth, w = [], 1.0
    for r in returns:
        w *= 1.0 + r
        wealth.append(w)
    peak_at, best, worst, at = 0, wealth[0], 0.0, (0, 0)
    for k, x in enumerate(wealth):
        if x > best:
            best, peak_at = x, k
        if x / best - 1.0 < worst:
            worst, at = x / best - 1.0, (peak_at, k)
    top = wealth[at[0]]
    back = next((k for k in range(at[1], len(wealth)) if wealth[k] >= top), None)
    return {"depth": worst, "peak": times[at[0]][:10], "trough": times[at[1]][:10],
            "recovered": None if back is None else times[back][:10]}  # fmt: skip


def shuffled(returns: Sequence[float], draws: int, seed: int) -> dict[str, Any]:
    """The largest drawdowns of the same daily returns in random orders.

    A random order keeps each day's return and drops any run of good or bad days. So it shows
    how deep a drawdown the edge and the risk alone give.

    Args:
        returns: The bankroll's daily returns.
        draws: The random orders.
        seed: The random seed.

    Returns:
        The draws' drawdowns, sorted; their median; and the share at least as deep as the
        recorded order's.
    """
    rng = random.Random(seed)
    own = drawdown(_wealth(returns))
    found, pool = [], list(returns)
    for _ in range(draws):
        rng.shuffle(pool)
        found.append(drawdown(_wealth(pool)))
    found.sort()
    return {"experiment": "shuffled drawdown", "draws": draws, "seed": seed, "recorded": own,
            "median": statistics.median(found), "deeper": sum(d <= own for d in found) / draws,
            "drawdowns": [round(d, 4) for d in found]}  # fmt: skip


def _wealth(returns: Sequence[float]) -> list[float]:
    """The wealth path of a run of returns, from 1.

    Args:
        returns: The returns, in order.

    Returns:
        The wealth after each return.
    """
    out, w = [], 1.0
    for r in returns:
        w *= 1.0 + r
        out.append(w)
    return out


def yearly(times: Sequence[str], returns: Sequence[float], bills: Sequence[float],
           ) -> list[dict[str, Any]]:  # fmt: skip
    """The bankroll's and the bills' return in each calendar year.

    Args:
        times: The ISO times, in order.
        returns: The bankroll's return on each.
        bills: The bills' return on each.

    Returns:
        One line per year, with ``year``, ``return`` and ``bills``.
    """
    grown: dict[int, list[float]] = {}
    for t, r, b in zip(times, returns, bills, strict=True):
        g = grown.setdefault(int(t[:4]), [1.0, 1.0])
        g[0] *= 1.0 + r
        g[1] *= 1.0 + b
    return [
        {"year": y, "return": g[0] - 1.0, "bills": g[1] - 1.0} for y, g in sorted(grown.items())
    ]


def expected_drawdown(growth: float, volatility: float, years: float) -> dict[str, Any]:
    """Magdon-Ismail and Atiya's (2004) expected maximum drawdown of a long, profitable record.

    It reads the bankroll's log value as a Brownian motion with drift. Their limit for a long
    record is ``(s^2 / m) * (0.63519 + 0.5 * log(T) + log(m / s))``.

    Args:
        growth: The bankroll's return a year, compounded.
        volatility: The standard deviation of its return a year.
        years: The record's length in years.

    Returns:
        ``log_depth``, the expected drawdown of the log value; ``depth``, the same as a share of
        the peak; and ``scale``, ``m^2 T / (2 s^2)``, which must be large for the limit to hold.
    """
    m, s = math.log1p(growth), volatility
    log_depth = (s * s / m) * (0.63519 + 0.5 * math.log(years) + math.log(m / s))
    scale = m * m * years / (2.0 * s * s)
    return {"experiment": "expected drawdown", "log_depth": log_depth,
            "depth": 1.0 - math.exp(-log_depth), "scale": scale}  # fmt: skip
