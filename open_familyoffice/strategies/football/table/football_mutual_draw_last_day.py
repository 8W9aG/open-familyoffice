"""Back the draw on the last day when a draw keeps both teams up.

The table and the test of danger are those of :mod:`football_relegation_sensitive_games`. A
match is bet when three things are true. It is the last match of the season for both teams.
Both teams can still be relegated and can still stay up. A draw keeps each of them up for
certain. The rule then backs the draw with one unit, at the best price among the individual
bookmakers. The forecast
for the scoring checks is the mean odds across the same bookmakers, as probabilities scaled to
sum to 1.

The parameters give the relegated places as ``<division>_relegated``, or as
``<division>_<teams>_relegated`` for a season with that many teams. A division with no
``_relegated`` gets forecasts but no bets.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_relegation_desired_result import (
    DRAW,
    best,
)
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    ROUNDS_LEFT,
    Table,
    mean_probs,
    table,
)


def relegated_places(standing: Table, division: str, params: Mapping[str, Any]) -> int | None:
    """The number of places in which a team of the division can be relegated.

    Args:
        standing: The table of the division and season before the date.
        division: The division's code.
        params: The strategy's parameters: ``<division>_relegated`` and
            ``<division>_<teams>_relegated``.

    Returns:
        The value for the season's count of teams, else the division's value, else None.
    """
    default = params.get(f"{division}_relegated")
    found = params.get(f"{division}_{len(standing.points)}_relegated", default)
    return None if found is None else int(found)


def safe_with_draw(standing: Table, team: str, opponent: str, relegated: int) -> bool:
    """Whether a draw with the opponent keeps the team out of the bottom places for certain.

    Args:
        standing: The table before the match.
        team: The team, with this match as its last.
        opponent: The other team in the match.
        relegated: The number of places in which a team can be relegated.

    Returns:
        True when fewer than ``n - relegated`` other teams can reach the team's points plus 1.
        A third team's highest total counts a win in each match it has left. The opponent's
        total counts the draw.
    """
    floor = standing.points[team] + 1
    reach = sum(
        1 for t in standing.points if t not in (team, opponent) and standing.highest(t) >= floor
    )
    reach += standing.points[opponent] + 1 >= floor
    return reach < len(standing.points) - relegated


def mutual(standing: Table, match: betting.Match, relegated: int, rounds: int) -> bool:
    """Whether a draw saves both teams of a last-day match in which both are in danger.

    Args:
        standing: The table before the match.
        match: The fixture.
        relegated: The number of places in which a team can be relegated.
        rounds: The most matches that each team may have left, this one included.

    Returns:
        True when, for both teams, this is at most their ``rounds``-th match from the end,
        they can still be relegated and still stay up, and a draw keeps them up for certain.
    """
    pair = (match.home, match.away)
    if any(t not in standing.points for t in pair):
        return False
    return all(
        standing.left[t] <= rounds
        and standing.can_drop(t, relegated)
        and standing.can_stay(t, relegated)
        and safe_with_draw(standing, t, other, relegated)
        for t, other in (pair, pair[::-1])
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
        params: The strategy's parameters: ``rounds_left``, ``<division>_relegated`` and
            ``<division>_<teams>_relegated``.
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
        if (key := (m.division, m.season)) not in tables:
            tables[key] = table(history, m.division, m.season)
        standing = tables[key]
        relegated = relegated_places(standing, m.division, params)
        bets: tuple[betting.Bet, ...] = ()
        if relegated is not None and mutual(standing, m, relegated, rounds):
            book, prices = best(quotes, DRAW)
            bets = (betting.Bet(DRAW, 1.0, book, prices[DRAW]),)
        forecasts.append(betting.Forecast(m.key, mean_probs(quotes), bets))
    return forecasts, None
