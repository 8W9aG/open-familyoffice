"""Pool the four sleeves' own runs under other rules of capital, and at other prices (#3781).

The paper on ``commodities-daily-four-drawn-rules-shared-pool`` asks where the pool's return
comes from. ``past_risk_pool.replay`` runs the four members once. This module then holds those
runs under other rules, each with the harness's own code:

- the shared pool with another cap.
- the minimum-variance weights of the pool's parent.
- fixed quarters.

It also reprices the football member's bets. The paper on that member found that most of its
prices are above the market's maximum price in the same file. Every other rule and price here
is a diagnostic on known data. None is a portfolio.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.betting import betting_portfolios as bp
from open_familyoffice.costs import cash
from open_familyoffice.data.markets import football
from open_familyoffice.schedule import DAILY
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import BEST, CONSENSUS

UNIT = "commodities-daily-four-drawn-rules-shared-pool"
PARENT = "commodities-daily-four-drawn-rules-minvar"
FUTURES, FOOTBALL, CREDIT, METALS = (
    "commodity-futures-restrictive-policy",
    "football-odds-dispersion-named-books",
    "hyg-equity-stale-exit",
    "metals-etf-weekly-shock-uptrend",
)
MEMBERS = (FUTURES, FOOTBALL, CREDIT, METALS)
PRICED = (FUTURES, CREDIT, METALS)  # the three members that hold prices, not bets
TAKEN, CAPPED, UNDER, AVERAGE = "taken", "cut to maximum", "at or under maximum", "average"
PRICES = (TAKEN, CAPPED, UNDER, AVERAGE)


@dataclass(frozen=True)
class Path:
    """One rule's book, on the calendar of the four members.

    Attributes:
        returns: The book's net return in each period.
        weights: Each member's weight in each period, by its id.
        parts: What each member adds in each period: its weight times its excess return.
        cost: The cost of moving money between the members, summed over the periods.
        report: What the shared pool reports, such as the periods that it scaled down.
    """

    returns: np.ndarray
    weights: dict[str, np.ndarray]
    parts: dict[str, np.ndarray]
    cost: float
    report: dict[str, float]


class Book:
    """The four members' runs on one calendar.

    Attributes:
        runs: Each member's run alone, by its id.
        times: The end of each period of the calendar.
        bills: The bill return of each period.
        alone: Each member's net return alone on the calendar, by its id.
        excess: Each member's return over the bills, by its id.
        rows: Each member's returns, excess returns and exposures on the calendar, by its id.
    """

    def __init__(self, kept: Mapping[str, Any]) -> None:
        """Align the runs.

        Args:
            kept: The ``replays`` and the ``bills`` that ``past_risk_pool.replay`` returned.
        """
        self.runs = dict(kept["replays"])
        self.times = sorted({t for run in self.runs.values() for t in run.times})
        stamps = [datetime.fromisoformat(t) for t in self.times]
        known = cash.bill_returns(kept["bills"], stamps)
        self.bills = np.array([known.get(t, 0.0) for t in stamps])
        self.rows = {s: bp.aligned(r, self.times, self.bills) for s, r in self.runs.items()}
        self.alone = {s: np.array(row[0]) for s, row in self.rows.items()}
        self.excess = {s: np.array(row[1]) for s, row in self.rows.items()}

    def hold(self, portfolio: units.Portfolio) -> Path:
        """Hold the runs as the harness does for one portfolio.

        Args:
            portfolio: The portfolio, which gives the weighting and the cap.

        Returns:
            The book's path.
        """
        returns, _, path, report = bp.weigh(
            portfolio, self.runs, self.times, list(self.bills), DAILY, self.rows
        )
        weights = {s: np.array(path[s]) for s in self.runs}
        parts = {s: weights[s] * self.excess[s] for s in self.runs}
        gross = self.bills + sum(parts.values())
        got = np.array(returns)
        return Path(got, weights, parts, float((gross - got).sum()),
                    {k: v.value for k, v in report.items()})  # fmt: skip


def quarters(pool: units.Portfolio) -> units.Portfolio:
    """The same members at a fixed quarter of the money each, rebalanced each day.

    Args:
        pool: The shared pool.

    Returns:
        The portfolio, with equal weights and no cap.
    """
    return replace(pool, weighting=None, cap=None)


def swapped(bills: np.ndarray, excess: Mapping[str, np.ndarray],
            weights: Mapping[str, np.ndarray]) -> np.ndarray:  # fmt: skip
    """A book from given weights: the bills plus each weight times its member's excess.

    It leaves out the cost of moving money, so it can mix the weights of two rules.

    Args:
        bills: The bill return of each period.
        excess: Each member's return over the bills, by its id.
        weights: Each member's weight in each period, by its id.

    Returns:
        The book's returns.
    """
    return bills + sum(weights[s] * excess[s] for s in weights)


def repriced(bet: betting.Bet, best: Sequence[float] | None, mean: Sequence[float],
             price: str) -> betting.Bet | None:  # fmt: skip
    """One of the football member's bets at another price.

    Args:
        bet: The bet at the named bookmaker's price.
        best: The market's maximum price of each outcome, or None when the file has none.
        mean: The market's mean price of each outcome.
        price: One of :data:`PRICES`.

    Returns:
        The bet, or None when the bet has no place at that price: ``UNDER`` drops a bet whose
        price is above the maximum. A changed price names the file's column in place of the
        bookmaker, because the replay checks each price against the column that it names.

    Raises:
        ValueError: ``price`` is not one of :data:`PRICES`.
    """
    top = best[bet.outcome] if best is not None else None
    if price == TAKEN:
        return bet
    if price == CAPPED:
        low = top is not None and top < bet.odds
        return replace(bet, odds=top, bookmaker=BEST) if low else bet
    if price == UNDER:
        return bet if top is None or bet.odds <= top else None
    if price == AVERAGE:
        return replace(bet, odds=mean[bet.outcome], bookmaker=CONSENSUS)
    raise ValueError(f"no price {price!r}: give one of {', '.join(PRICES)}")


def at_price(step: Callable[..., Any], price: str) -> Callable[..., Any]:
    """The football rule with the same bets, each settled at another price.

    Args:
        step: The rule's ``step``.
        price: One of :data:`PRICES`.

    Returns:
        A ``step`` that makes the rule's choices, then changes the price of each bet.
    """

    def stepped(history: Any, upcoming: Sequence[betting.Match], params: Any,
                state: Any = None) -> Any:  # fmt: skip
        """Call the rule, and reprice its bets.

        Args:
            history: The matches before the date.
            upcoming: The date's fixtures, with their pre-match prices only.
            params: The rule's parameters.
            state: The rule's state.

        Returns:
            The forecasts, with the repriced bets, and the state.
        """
        forecasts, state = step(history, upcoming, params, state)
        by_key = {m.key: m for m in upcoming}
        out = []
        for fc in forecasts:
            match = by_key[fc.match_key]
            best = match.three_way(BEST, football.PRE)
            mean = match.three_way(CONSENSUS, football.PRE)
            bets = [b for bet in fc.bets if (b := repriced(bet, best, mean, price)) is not None]
            out.append(replace(fc, bets=tuple(bets)))
        return out, state

    return stepped
