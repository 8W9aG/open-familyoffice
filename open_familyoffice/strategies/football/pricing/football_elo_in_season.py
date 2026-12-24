"""Back the side that an Elo rating rates well above its odds, late enough in the season.

This revises :mod:`football_elo_disagreement`, and reuses its ratings, its gap between the two
expected home scores and its bet. It adds one condition on each bet. Each team must have at
least ``season_matches`` rated matches in its pool in the match's season. A rating carried over
from the last season does not know of the squad changes between seasons, and the odds do. After
some rounds of the season, the rating has read the new squad's results.

The forecast for the scoring checks is the mean odds across the individual bookmakers, as in the
revised unit.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_elo_disagreement as parent

SEASON_MATCHES = 10  # the fewest rated matches of each team in its pool in the match's season

Counts = dict[tuple[str, str, str], int]  # (pool, season, team) -> rated matches


def count(counts: Counts, match: betting.Match) -> None:
    """Add one completed match to each team's count of the season.

    Args:
        counts: The count of rated matches of each ``(pool, season, team)``.
        match: The match. A match with no result is not counted, as the ratings don't read it.
    """
    if match.home_goals is None or match.away_goals is None:
        return
    name = parent.pool(match.division)
    for team in (match.home, match.away):
        key = (name, match.season, team)
        counts[key] = counts.get(key, 0) + 1


def in_season(counts: Counts, match: betting.Match, season_matches: int) -> bool:
    """Whether both teams have enough rated matches of the season for a bet.

    Args:
        counts: The count of rated matches of each ``(pool, season, team)``.
        match: The match.
        season_matches: The fewest rated matches of each team in the match's season.

    Returns:
        True when each team has at least ``season_matches``.
    """
    name = parent.pool(match.division)
    return all(
        counts.get((name, match.season, t), 0) >= season_matches for t in (match.home, match.away)
    )


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in date order. Each call extends the last one.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``k0``, ``threshold``, ``min_matches`` and
            ``season_matches``.
        state: ``(matches read, Ratings, Counts)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (matches read, Ratings, Counts))``.
    """
    seen, ratings, counts = state if state is not None else (0, parent.Ratings(), {})
    k0 = float(params.get("k0", parent.K0))
    threshold = float(params.get("threshold", parent.THRESHOLD))
    min_matches = int(params.get("min_matches", parent.MIN_MATCHES))
    season_matches = int(params.get("season_matches", SEASON_MATCHES))
    for m in history[seen:]:
        ratings.update(m, k0)
        count(counts, m)
    forecasts = []
    for m in upcoming:
        ready = ratings.ready(m, min_matches) and in_season(counts, m, season_matches)
        elo = ratings.expected(m) if ready else None
        if (fc := parent.forecast(m, elo, threshold)) is not None:
            forecasts.append(fc)
    return forecasts, (len(history), ratings, counts)
