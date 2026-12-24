"""Back the team for which a match is significant against an opponent for which it isn't.

The source is Goddard and Asimakopoulos (2004). A match is significant for a team when the team
can still reach the top places (the title or promotion) or can still be relegated. Each other
team is projected to take one point from each match it has left, as the source assumes. The
rule builds each division's table for the season from the earlier results. A win gets 3 points
and a draw 1 point. Point deductions aren't in the data. A level total counts as possible,
because the rule doesn't apply the tie-breaks. When the match is significant for one team only,
the rule bets one unit on that team to win. It takes the best price among the bookmakers.
The forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.

The parameters give the top places as ``<division>_top`` and the relegated teams as
``<division>_relegated``, or as ``<division>_<season>_relegated`` for one season. A division
with no ``_top`` gets forecasts but no bets.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    AWAY,
    HOME,
    Table,
    mean_probs,
    table,
)


def projected(standing: Table, team: str) -> int:
    """The team's projected final total: its points and one point for each match it has left.

    Args:
        standing: The table.
        team: The team.

    Returns:
        The projected total.
    """
    return standing.points[team] + standing.left[team]


def can_top(standing: Table, team: str, top: int) -> bool:
    """Whether the team can still reach the top ``top`` places, the others projected.

    Args:
        standing: The table.
        team: The team.
        top: The number of top places.

    Returns:
        True when fewer than ``top`` other teams' projected totals are above the team's
        highest total.
    """
    ceiling = standing.highest(team)
    above = sum(1 for t in standing.points if t != team and projected(standing, t) > ceiling)
    return above < top


def can_drop(standing: Table, team: str, relegated: int) -> bool:
    """Whether the team can still be relegated, the others projected.

    Args:
        standing: The table.
        team: The team.
        relegated: The number of teams relegated.

    Returns:
        True when at least ``n - relegated`` other teams' projected totals are level with or
        above the team's points.
    """
    floor = standing.points[team]
    level = sum(1 for t in standing.points if t != team and projected(standing, t) >= floor)
    return level >= len(standing.points) - relegated


def significant(standing: Table, team: str, top: int, relegated: int) -> bool:
    """Whether a match is significant for the team.

    Args:
        standing: The table.
        team: The team.
        top: The number of top places.
        relegated: The number of teams relegated.

    Returns:
        True when the team can still reach the top places or can still be relegated.
    """
    return can_top(standing, team, top) or can_drop(standing, team, relegated)


def backed(standing: Table, match: betting.Match, top: int, relegated: int) -> int | None:
    """The outcome index of the team for which the match alone is significant, or None.

    Args:
        standing: The table before the match.
        match: The fixture.
        top: The number of top places.
        relegated: The number of teams relegated.

    Returns:
        :data:`HOME` or :data:`AWAY`, or None when the match is significant for both teams or
        for neither, or a team has no row in the table.
    """
    if match.home not in standing.points or match.away not in standing.points:
        return None
    home = significant(standing, match.home, top, relegated)
    away = significant(standing, match.away, top, relegated)
    if home == away:
        return None
    return HOME if home else AWAY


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
        params: The strategy's parameters: ``<division>_top``, ``<division>_relegated`` and
            ``<division>_<season>_relegated``.
        state: Unused; the rule builds the table again from the history each date.

    Returns:
        ``(forecasts, None)``.
    """
    del state  # the table is rebuilt from the history
    tables: dict[tuple[str, str], Table] = {}
    forecasts = []
    for m in upcoming:
        quotes = [(book, q) for book in BOOKS if (q := m.three_way(book, football.PRE))]
        if not quotes:
            continue
        bets: tuple[betting.Bet, ...] = ()
        top = params.get(f"{m.division}_top")
        if top is not None:
            if (key := (m.division, m.season)) not in tables:
                tables[key] = table(history, m.division, m.season)
            default = params.get(f"{m.division}_relegated", 0)
            relegated = int(params.get(f"{m.division}_{m.season}_relegated", default))
            outcome = backed(tables[key], m, int(top), relegated)
            if outcome is not None:
                book, prices = max(quotes, key=lambda bq: bq[1][outcome])
                bets = (betting.Bet(outcome, 1.0, book, prices[outcome]),)
        forecasts.append(betting.Forecast(m.key, mean_probs(quotes), bets))
    return forecasts, None
