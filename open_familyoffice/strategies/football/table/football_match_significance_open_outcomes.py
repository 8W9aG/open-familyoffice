"""Back the team with an open outcome at stake against an opponent whose outcomes are settled.

This is a revision of :mod:`football_match_significance` (Goddard and Asimakopoulos 2004). That
unit counted an outcome as at stake while it was still possible, so a team that was already
promoted still had something at stake. This unit counts an outcome only while it is open: still
possible, and not yet certain.

Each division has tiers of top places: the title (``title`` places), the automatic promotion
places (``<division>_up``) and the play-off places (``<division>_top``). It has one tier of
relegation places (``<division>_relegated``, or ``<division>_<season>_relegated`` for one
season). A tier with no parameter isn't used.

- A top tier of ``k`` places is possible for a team as in the first unit. Then fewer than
  ``k`` other teams are projected above the team's highest total. It is certain when fewer than
  ``k`` other teams have a highest total level with or above the team's points.
- Relegation is possible as in the first unit: at least ``n - R`` other teams are projected
  level with or above the team's points. It is certain when at least ``n - R`` other teams
  have more points than the team's highest total.
- No outcome is certain before every team has played ``n - 1`` matches. This guards against a
  table that doesn't yet hold every team.

A level total counts as a risk, because the rule doesn't apply the tie-breaks. Sometimes one team
has an open outcome and the other has none. Then the rule bets one unit on the first team to
win, at the best price among the bookmakers. The forecast for the scoring checks is the mean odds
across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_match_significance import (
    can_drop,
    can_top,
)
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    AWAY,
    HOME,
    Table,
    mean_probs,
    table,
)


def settled_table(standing: Table) -> bool:
    """Whether every team has played at least ``n - 1`` matches, so an outcome can be certain.

    Args:
        standing: The table.

    Returns:
        True when no team has more than ``n - 1`` matches left.
    """
    half = len(standing.points) - 1
    return all(left <= half for left in standing.left.values())


def sure_top(standing: Table, team: str, top: int) -> bool:
    """Whether the team finishes in the top ``top`` places for certain.

    Args:
        standing: The table.
        team: The team.
        top: The number of top places.

    Returns:
        True when fewer than ``top`` other teams have a highest total level with or above the
        team's points.
    """
    floor = standing.points[team]
    reach = sum(1 for t in standing.points if t != team and standing.highest(t) >= floor)
    return reach < top


def sure_drop(standing: Table, team: str, relegated: int) -> bool:
    """Whether the team is relegated for certain.

    Args:
        standing: The table.
        team: The team.
        relegated: The number of teams relegated.

    Returns:
        True when at least ``n - relegated`` other teams have more points than the team's
        highest total.
    """
    ceiling = standing.highest(team)
    above = sum(1 for t, p in standing.points.items() if t != team and p > ceiling)
    return above >= len(standing.points) - relegated


def at_stake(standing: Table, team: str, tops: Sequence[int], relegated: int) -> bool:
    """Whether any of the team's outcomes is open: possible, and not yet certain.

    Args:
        standing: The table.
        team: The team.
        tops: The sizes of the division's top tiers.
        relegated: The number of teams relegated, 0 for none.

    Returns:
        True when a top tier or relegation is open for the team.
    """
    settled = settled_table(standing)
    for top in tops:
        if can_top(standing, team, top) and not (settled and sure_top(standing, team, top)):
            return True
    if relegated <= 0 or not can_drop(standing, team, relegated):
        return False
    return not (settled and sure_drop(standing, team, relegated))


def backed(
    standing: Table, match: betting.Match, tops: Sequence[int], relegated: int
) -> int | None:
    """The outcome index of the team with an open outcome against an opponent with none.

    Args:
        standing: The table before the match.
        match: The fixture.
        tops: The sizes of the division's top tiers.
        relegated: The number of teams relegated.

    Returns:
        :data:`HOME` or :data:`AWAY`, or None when both teams or neither have an open outcome,
        or a team has no row in the table.
    """
    if match.home not in standing.points or match.away not in standing.points:
        return None
    home = at_stake(standing, match.home, tops, relegated)
    away = at_stake(standing, match.away, tops, relegated)
    if home == away:
        return None
    return HOME if home else AWAY


def tiers(params: Mapping[str, Any], division: str) -> list[int]:
    """The sizes of a division's top tiers, from its parameters.

    Args:
        params: The strategy's parameters.
        division: The division code.

    Returns:
        The title, automatic promotion and play-off places that the parameters give, or an
        empty list when the division has no ``<division>_top``, so the rule doesn't bet it.
    """
    if f"{division}_top" not in params:
        return []
    names = ("title", f"{division}_up", f"{division}_top")
    return [int(params[n]) for n in names if n in params]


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
        params: The strategy's parameters: ``title``, ``<division>_up``, ``<division>_top``,
            ``<division>_relegated`` and ``<division>_<season>_relegated``.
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
        if tops := tiers(params, m.division):
            if (key := (m.division, m.season)) not in tables:
                tables[key] = table(history, m.division, m.season)
            default = params.get(f"{m.division}_relegated", 0)
            relegated = int(params.get(f"{m.division}_{m.season}_relegated", default))
            outcome = backed(tables[key], m, tops, relegated)
            if outcome is not None:
                book, prices = max(quotes, key=lambda bq: bq[1][outcome])
                bets = (betting.Bet(outcome, 1.0, book, prices[outcome]),)
        forecasts.append(betting.Forecast(m.key, mean_probs(quotes), bets))
    return forecasts, None
