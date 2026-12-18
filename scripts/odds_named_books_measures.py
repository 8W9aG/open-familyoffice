"""The pure measures of the paper on ``football-odds-dispersion-named-books`` (#3466).

``scripts/odds_named_books_study.py`` replays the rule and keeps each bet as a :class:`Placed`.
The functions here describe the bets. They read no store, so
``tests/test_odds_named_books_measures.py`` tests them on made-up matches. The count, the mean,
the drawdown and the monthly wealth come from ``flb_portugal_measures``, so that the two football
papers measure the same way.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

import flb_portugal_measures as fm

from open_familyoffice import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football_odds_dispersion import BEST, CONSENSUS

ODDSPORTAL_FROM = "1920"  # the first season whose Avg and Max come from Oddsportal, not Betbrain


@dataclass(frozen=True)
class Placed:
    """One bet of the rule, with what the paper reads about it.

    Attributes:
        played: The match's date.
        season: The season, such as "2324".
        division: The division, such as "E0".
        key: The match's key and the outcome bet on, to compare two rules' bets.
        book: The named bookmaker that gave the price.
        odds: The price taken.
        won: True when the outcome happened.
        consensus: 1 over the mean pre-match odds of the outcome, before scaling.
        consensus_fair: The consensus of the outcome, its three values scaled to sum to 1.
        book_fair: The bookmaker's own probability of the outcome, its three prices scaled to 1.
        book_margin: The bookmaker's margin: the sum of 1 over its three prices, less 1.
        best_any: football-data's ``Max`` price of the outcome, or None.
        average: The mean pre-match price of the outcome (``Avg``).
        closing: Shin's closing probability of the outcome, or None.
        closing_best: The best closing price of the outcome among the named bookmakers, or None.
        closing_own: The same bookmaker's closing price of the outcome, or None.
    """

    played: date
    season: str
    division: str
    key: tuple[str, str, str, int]
    book: str
    odds: float
    won: bool
    consensus: float
    consensus_fair: float
    book_fair: float
    book_margin: float
    best_any: float | None
    average: float
    closing: float | None
    closing_best: float | None
    closing_own: float | None

    @property
    def pnl(self) -> float:
        """The profit of one unit staked at the price taken."""
        return fm.profit(self.odds, self.won)

    @property
    def clv(self) -> float | None:
        """The closing line value: the price times Shin's closing probability, less 1."""
        return self.odds * self.closing - 1.0 if self.closing is not None else None

    @property
    def above_max(self) -> bool:
        """True when the price is above football-data's ``Max`` for the same outcome."""
        return self.best_any is not None and self.odds > self.best_any

    @property
    def era(self) -> str:
        """The source of the match's ``Avg`` and ``Max``: "Betbrain" or "Oddsportal"."""
        return "Oddsportal" if self.season >= ODDSPORTAL_FROM else "Betbrain"


def placed(match: betting.Match, bet: betting.Bet,
           closing: tuple[float, float, float] | None) -> Placed:  # fmt: skip
    """The :class:`Placed` of one bet of the rule.

    Args:
        match: The completed match.
        bet: The rule's bet on it.
        closing: Shin's closing probabilities of the match, or None.

    Returns:
        The bet, with the measures that the paper reads.
    """
    mean = match.three_way(CONSENSUS, football.PRE)
    own = match.three_way(bet.bookmaker, football.PRE)
    if mean is None or own is None:
        raise ValueError(f"{match.key} has no mean price or no price of {bet.bookmaker}")
    i = bet.outcome
    booksum = sum(1.0 / o for o in own)
    meansum = sum(1.0 / o for o in mean)
    best = match.three_way(BEST, football.PRE)
    own_close = match.three_way(bet.bookmaker, football.CLOSING)
    return Placed(match.played, match.season, match.division, (*match.key, i), bet.bookmaker,
                  bet.odds, match.outcome == i, 1.0 / mean[i], 1.0 / mean[i] / meansum,
                  1.0 / own[i] / booksum,
                  booksum - 1.0, best[i] if best else None, mean[i],
                  closing[i] if closing else None, fm.best_closing(match, i),
                  own_close[i] if own_close else None)  # fmt: skip


def group(name: str, bets: Sequence[Placed], kind: str = "group") -> dict[str, Any]:
    """A results line for a group of bets.

    Args:
        name: The group's name.
        bets: Its bets.
        kind: The line's experiment.

    Returns:
        The line, with ``flb_portugal_measures.summary``'s fields, the share that won and the
        mean price.
    """
    won = sum(b.won for b in bets) / len(bets) if bets else None
    odds = statistics.fmean(b.odds for b in bets) if bets else None
    return {"experiment": kind, "group": name, **fm.summary([b.pnl for b in bets]),
            "won_share": won, "mean_odds": odds}  # fmt: skip


def at_price(bets: Iterable[Placed], price: Callable[[Placed], float | None]) -> list[float]:
    """The profit of the same bets at another price, where it exists.

    Args:
        bets: The bets.
        price: Gives a bet's other price, or None.

    Returns:
        The profit per unit staked of each bet that has the other price.
    """
    return [fm.profit(p, b.won) for b in bets if (p := price(b)) is not None]


def capped(bet: Placed) -> float:
    """The price of a bet, cut down to football-data's ``Max`` where ``Max`` is lower.

    Args:
        bet: The bet.

    Returns:
        ``min(odds, Max)``, or the odds when the match has no ``Max``.
    """
    return min(bet.odds, bet.best_any) if bet.best_any is not None else bet.odds


def overlap(ours: Iterable[Placed], theirs: Iterable[tuple[str, str, str, int]]) -> int:
    """How many of the rule's bets another rule also placed, on the same outcome of a match.

    Args:
        ours: The rule's bets.
        theirs: The other rule's keys, each a match key and an outcome.

    Returns:
        The count of shared keys.
    """
    return len({b.key for b in ours} & set(theirs))


def medians(bets: Sequence[Placed]) -> dict[str, Any]:
    """The medians that say how far the bookmaker's line is from the market's.

    Args:
        bets: The bets, at least one.

    Returns:
        The median gap of the bookmaker's own probability under the scaled consensus, its median
        margin,
        the median price over ``Max`` of the bets above it, and the count of each.
    """
    above = [b.odds / b.best_any - 1.0 for b in bets if b.above_max and b.best_any]
    return {"count": len(bets),
            "gap": statistics.median(b.consensus_fair - b.book_fair for b in bets),
            "margin": statistics.median(b.book_margin for b in bets),
            "over_max": statistics.median(above) if above else None,
            "above": len(above)}  # fmt: skip


def held(bets: Sequence[Placed]) -> dict[str, Any]:
    """What the bets that have the same bookmaker's closing price say about stale prices.

    Args:
        bets: The rule's bets.

    Returns:
        The count with a closing price of their own bookmaker, the share whose price did not
        move, the share whose closing price is lower, and the summary of those bets at the price
        taken and at that closing price. With no such bet, the shares are None.
    """
    closed = [b for b in bets if b.closing_own is not None]
    n = len(closed)
    return {"count": n,
            "same": sum(b.closing_own == b.odds for b in closed) / n if n else None,
            "lower": sum((b.closing_own or 0.0) < b.odds for b in closed) / n if n else None,
            "taken": fm.summary([b.pnl for b in closed]),
            "at_close": fm.summary(at_price(closed, lambda b: b.closing_own))}  # fmt: skip
