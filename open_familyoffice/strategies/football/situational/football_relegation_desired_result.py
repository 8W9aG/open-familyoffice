"""Back the result that the team in danger of relegation needs in a sensitive last-day match.

The source is Elaad, Kantor and Krumer (2018). Their outcome is the "desired result": a win, or a
draw when a draw is enough. The sensitive match, team A and the table are those of
:mod:`football_relegation_sensitive_games`. When a draw keeps team A up for certain, the rule
backs team A's win and the draw with one unit. It splits the unit in proportion to the two
outcomes' implied probabilities, so that both pay the same. Otherwise it backs team A's win with
one unit. Each outcome is at the best price among the individual bookmakers.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    HOME,
    ROUNDS_LEFT,
    Prices,
    Table,
    mean_probs,
    table,
    team_a,
)

DRAW = 1  # the outcome index of the draw


def sensitive(
    standing: Table, match: betting.Match, params: Mapping[str, Any], rounds: int
) -> tuple[int, int] | None:
    """Team A's outcome index and the relegated places, when the match is sensitive.

    This is the test in :func:`football_relegation_sensitive_games.step`. That module is left
    as it is, because its source is part of its recorded backtest's fingerprint.

    Args:
        standing: The table of the match's division and season before the date.
        match: The fixture.
        params: The strategy's parameters: ``<division>_relegated``,
            ``<division>_<teams>_relegated`` and ``<division>_top``.
        rounds: The most matches that team A may have left, this one included.

    Returns:
        ``(outcome, relegated)``, or None when the division has no ``_relegated`` or the match
        isn't sensitive.
    """
    teams = len(standing.points)
    default = params.get(f"{match.division}_relegated")
    relegated = params.get(f"{match.division}_{teams}_relegated", default)
    if relegated is None:
        return None
    top = int(params.get(f"{match.division}_top", 0))
    outcome = team_a(standing, match, int(relegated), top, rounds)
    return None if outcome is None else (outcome, int(relegated))


def best(quotes: Sequence[tuple[str, Prices]], outcome: int) -> tuple[str, Prices]:
    """The bookmaker with the best price on one outcome.

    Args:
        quotes: Each bookmaker's code and its three prices ``(H, D, A)``.
        outcome: The outcome index.

    Returns:
        The bookmaker's code and its three prices.
    """
    return max(quotes, key=lambda bq: bq[1][outcome])


def draw_enough(standing: Table, team: str, relegated: int) -> bool:
    """Whether a draw keeps the team out of the bottom ``relegated`` places for certain.

    Args:
        standing: The table before the team's last match.
        team: The team, with one match left.
        relegated: The number of teams relegated.

    Returns:
        True when fewer than ``n - relegated`` other teams can reach the team's points plus 1.
        Each other team's highest total counts a win in each match it has left.
    """
    floor = standing.points[team] + 1
    reach = sum(1 for t in standing.points if t != team and standing.highest(t) >= floor)
    return reach < len(standing.points) - relegated


def dutch(prices: Mapping[int, tuple[str, float]]) -> tuple[betting.Bet, ...]:
    """One unit split over the outcomes so that each pays the same.

    Args:
        prices: Each outcome's bookmaker and decimal price.

    Returns:
        One bet on each outcome. Its stake is the outcome's implied probability over the sum.
    """
    total = sum(1.0 / odds for _, odds in prices.values())
    return tuple(
        betting.Bet(outcome, (1.0 / odds) / total, book, odds)
        for outcome, (book, odds) in prices.items()
    )


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``rounds_left``, ``<division>_relegated``,
            ``<division>_<teams>_relegated`` and ``<division>_top``.
        state: Unused; the rule builds the table again from the history each date.

    Returns:
        ``(forecasts, None)``.
    """
    del state  # the table is rebuilt from the history
    rounds = int(params.get("rounds_left", ROUNDS_LEFT))
    tables: dict[tuple[str, str], Table] = {}
    forecasts = []
    for m in upcoming:
        quotes = [(book, q) for book in BOOKS if (q := m.three_way(book, football.PRE))]
        if not quotes:
            continue
        bets: tuple[betting.Bet, ...] = ()
        if (key := (m.division, m.season)) not in tables:
            tables[key] = table(history, m.division, m.season)
        standing = tables[key]
        found = sensitive(standing, m, params, rounds)
        if found is not None:
            outcome, relegated = found
            team = m.home if outcome == HOME else m.away
            wanted = [outcome, DRAW] if draw_enough(standing, team, relegated) else [outcome]
            picks = {o: best(quotes, o) for o in wanted}
            bets = dutch({o: (book, prices[o]) for o, (book, prices) in picks.items()})
        forecasts.append(betting.Forecast(m.key, mean_probs(quotes), bets))
    return forecasts, None
