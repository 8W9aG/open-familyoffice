"""The pure measures of the paper on ``football-flb-calibration-portugal`` (#3169).

``scripts/flb_portugal_study.py`` replays the rule and keeps each bet as a :class:`Placed`. The
functions here summarise the bets and build the control rules' ``step`` functions. They read no
store, so ``tests/test_flb_portugal_measures.py`` tests them on made-up matches.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    best_three,
    margin_free,
)

Z_TEST = 1.6449  # the one-sided 5% level of the paper trade's test
Z_POWER = 0.8416  # the normal quantile of 80% power
SHORT = 1.50  # the best odds below which a side is short-priced: two thirds of the bets


@dataclass(frozen=True)
class Placed:
    """One bet, with what the paper reads about it.

    Attributes:
        played: The match's date.
        season: The season, such as "2324".
        team: The team bet on.
        home: True for a bet on the home team.
        odds: The best pre-match price, taken.
        book: The bookmaker that gave it.
        booksum: The sum of ``1 / best odds`` over the three outcomes.
        q: The side's margin-free probability.
        won: True when the side won.
        closing: Shin's closing probability of the side, or None with no closing price.
        average: The side's average pre-match price, or None.
        closing_best: The side's best closing price among the bookmakers, or None.
    """

    played: date
    season: str
    team: str
    home: bool
    odds: float
    book: str
    booksum: float
    q: float
    won: bool
    closing: float | None
    average: float | None
    closing_best: float | None

    @property
    def pnl(self) -> float:
        """The profit of one unit staked at the best price."""
        return profit(self.odds, self.won)


def profit(odds: float, won: bool) -> float:
    """The profit of one unit staked.

    Args:
        odds: The decimal price.
        won: True when the side won.

    Returns:
        ``odds - 1`` on a win, and -1 on a loss.
    """
    return odds - 1.0 if won else -1.0


def best_closing(match: betting.Match, outcome: int) -> float | None:
    """The best closing price of one outcome among the bookmakers of the rule.

    Args:
        match: The match, with its odds.
        outcome: 0 for the home team, 1 for the draw, 2 for the away team.

    Returns:
        The highest closing price, or None when no bookmaker has one.
    """
    from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

    found = [q[outcome] for b in BOOKS if (q := match.three_way(b, football.CLOSING))]
    return max(found) if found else None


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
    best = best_three(match)
    if best is None:
        raise ValueError(f"{match.key} has no best prices")
    qh, qa = margin_free(best)
    home = bet.outcome == 0
    average = match.three_way("Avg", football.PRE)
    return Placed(match.played, match.season, match.home if home else match.away, home,
                  bet.odds, bet.bookmaker, sum(1.0 / o for _, o in best), qh if home else qa,
                  match.outcome == bet.outcome,
                  closing[bet.outcome] if closing else None,
                  average[bet.outcome] if average else None,
                  best_closing(match, bet.outcome))  # fmt: skip


def summary(pnls: Sequence[float]) -> dict[str, Any]:
    """The count, the return per unit staked and its t-statistic.

    Args:
        pnls: The profit of each bet, per unit staked.

    Returns:
        ``count``, ``roi``, ``sd`` and ``t``. With fewer than 2 bets, ``sd`` and ``t`` are None.
    """
    count = len(pnls)
    roi = statistics.fmean(pnls) if pnls else None
    if count < 2:
        return {"count": count, "roi": roi, "sd": None, "t": None}
    sd = statistics.stdev(pnls)
    return {"count": count, "roi": roi, "sd": sd,
            "t": roi / (sd / math.sqrt(count)) if sd > 0 else None}  # fmt: skip


def group(name: str, bets: Sequence[Placed], kind: str = "group") -> dict[str, Any]:
    """A results line for a group of bets.

    Args:
        name: The group's name.
        bets: Its bets.
        kind: The line's experiment.

    Returns:
        The line, with :func:`summary`'s fields and the share that won.
    """
    won = sum(b.won for b in bets) / len(bets) if bets else None
    return {"experiment": kind, "group": name, **summary([b.pnl for b in bets]),
            "won_share": won}  # fmt: skip


def band_of(value: float, edges: Sequence[float]) -> int:
    """The index of the band that holds a value.

    Args:
        value: The value.
        edges: The inner edges, in increasing order. Band ``k`` is ``[edges[k-1], edges[k])``.

    Returns:
        The band's index, from 0 to ``len(edges)``.
    """
    return sum(value >= e for e in edges)


def calibration(bets: Sequence[Placed], edges: Sequence[float]) -> list[dict[str, Any]]:
    """For each band of ``1 / best odds``: the share that won, and the probabilities.

    Args:
        bets: The bets, or every side of a control.
        edges: The inner edges of the bands of ``1 / best odds``.

    Returns:
        One line per band that holds a bet: its count, the share that won, and the mean of the
        price's probability, the margin-free probability and Shin's closing probability, with
        the closing mean and the share that won over the bets that have a closing price.
    """
    lines = []
    for k in range(len(edges) + 1):
        inside = [b for b in bets if band_of(1.0 / b.odds, edges) == k]
        if not inside:
            continue
        closed = [b for b in inside if b.closing is not None]
        won = sum(b.won for b in inside) / len(inside)
        lines.append({"band": k, "count": len(inside), "won_share": won,
                      "se": math.sqrt(won * (1.0 - won) / len(inside)),
                      "price": statistics.fmean(1.0 / b.odds for b in inside),
                      "q": statistics.fmean(b.q for b in inside), "closed": len(closed),
                      "closing": statistics.fmean(b.closing or 0.0 for b in closed)
                      if closed else None,
                      "won_closed": sum(b.won for b in closed) / len(closed) if closed else None,
                      "z": gap_z(closed)})  # fmt: skip
    return lines


def gap_z(bets: Sequence[Placed]) -> float | None:
    """How far the share that won is above Shin's closing probability, in standard errors.

    Args:
        bets: Bets that all have a closing probability.

    Returns:
        (share that won - mean closing probability) / the share's binomial standard error, or
        None when there are no bets or the share is 0 or 1.
    """
    if not bets:
        return None
    won = sum(b.won for b in bets) / len(bets)
    if won in (0.0, 1.0):
        return None
    closing = statistics.fmean(b.closing or 0.0 for b in bets)
    return (won - closing) / math.sqrt(won * (1.0 - won) / len(bets))


def at_price(bets: Sequence[Placed], price: Callable[[Placed], float | None]) -> list[float]:
    """The profit of the same bets at another price, where it exists.

    Args:
        bets: The bets.
        price: Gives a bet's other price, or None.

    Returns:
        The profit per unit staked of each bet that has the other price.
    """
    return [profit(p, b.won) for b in bets if (p := price(b)) is not None]


def bets_needed(edge: float, sd: float, z_test: float = Z_TEST, z_power: float = Z_POWER) -> int:
    """The bets that a one-sided test needs to find a mean return of ``edge``.

    Args:
        edge: The mean profit per unit staked that the test plans for.
        sd: The standard deviation of one bet's profit.
        z_test: The test's normal quantile.
        z_power: The power's normal quantile.

    Returns:
        ``((z_test + z_power) * sd / edge) ** 2``, rounded up.
    """
    return math.ceil(((z_test + z_power) * sd / edge) ** 2)


def drawdown(wealth: Sequence[float]) -> float:
    """The largest fall of a wealth path from its running peak.

    Args:
        wealth: The wealth, in order.

    Returns:
        The maximum drawdown, as a negative share, or 0.0.
    """
    peak, worst = -math.inf, 0.0
    for w in wealth:
        peak = max(peak, w)
        worst = min(worst, w / peak - 1.0)
    return worst


def monthly(times: Sequence[str], returns: Sequence[float],
            bills: Sequence[float]) -> list[list[Any]]:  # fmt: skip
    """The wealth of the bankroll and of the bills at the last day of each month.

    Args:
        times: The replay's ISO times, in order.
        returns: The bankroll's return on each.
        bills: The bills' return on each, or empty for none.

    Returns:
        ``[day, bankroll wealth, bills wealth]`` rows, from 1, one per month and the last day.
    """
    rows, w, b = [], 1.0, 1.0
    for k, t in enumerate(times):
        w *= 1.0 + returns[k]
        b *= 1.0 + (bills[k] if bills else 0.0)
        last = k == len(times) - 1 or times[k + 1][:7] != t[:7]
        if last:
            rows.append([t[:10], round(w, 5), round(b, 5)])
    return rows


def control_step(pick: Callable[[betting.Match, tuple[tuple[str, float], ...]], list[int]]
                 ) -> Callable[..., tuple[list[betting.Forecast], None]]:  # fmt: skip
    """A ``step`` that bets the sides that ``pick`` names, at their best prices.

    The control starts at ``params["start"]``, the rule's first bet, so that it bets the same
    seasons.

    Args:
        pick: Gives the outcomes to bet on a fixture, from the fixture and its best prices.

    Returns:
        The ``step``. Its forecast is the margin-free probabilities, so the scores read the
        market's own view.
    """

    def step(_history: Sequence[betting.Match], upcoming: Sequence[betting.Match],
             params: Mapping[str, Any], _state: None = None
             ) -> tuple[list[betting.Forecast], None]:  # fmt: skip
        """The control's forecasts and bets for one match date.

        Args:
            _history: The matches before the date, which the control does not read.
            upcoming: The date's blind fixtures.
            params: The parameters, with ``start``, the first date to bet.
            _state: The last call's state, which the control does not keep.

        Returns:
            ``(forecasts, None)``.
        """
        forecasts = []
        for m in upcoming:
            best = best_three(m)
            if best is None or m.played < params["start"]:
                continue
            total = sum(1.0 / o for _, o in best)
            probs = tuple(1.0 / o / total for _, o in best)
            bets = tuple(betting.Bet(i, 1.0, best[i][0], best[i][1]) for i in pick(m, best))
            forecasts.append(betting.Forecast(m.key, probs, bets))
        return forecasts, None

    return step


def favourite(_match: betting.Match, best: Sequence[tuple[str, float]]) -> list[int]:
    """The shorter-priced of the home and the away team.

    Args:
        _match: The fixture, which the control does not read.
        best: Its best prices.

    Returns:
        The favourite's outcome, the home team on a tie.
    """
    return [0 if best[0][1] <= best[2][1] else 2]


def short(_match: betting.Match, best: Sequence[tuple[str, float]]) -> list[int]:
    """Each team whose best price is below :data:`SHORT`.

    Args:
        _match: The fixture, which the control does not read.
        best: Its best prices.

    Returns:
        The outcomes, home first.
    """
    return [i for i in (0, 2) if best[i][1] < SHORT]
