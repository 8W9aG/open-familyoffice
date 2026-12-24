"""Back the team that a shrunk goal difference favours when the league table favours its opponent.

This revises ``football_goal_difference_table``, which compared this season's raw goal difference
per match. After 10 to 20 matches, that goal difference is still mostly chance. Heuer and Rubner
(2009) find that near 14 matches, its noise is as large as the true spread between teams. They also
find that much of a team's strength carries over from last season. So this rule shrinks this
season's goal difference per match toward last season's in the same division. The shrunk value is
``(n * now + k * before) / (n + k)``. Here ``now`` is the goal difference per match this season, and
``before`` is last season's. ``n`` is this season's matches played, and ``k`` is ``prior_matches``.
The rule bets when four conditions are true. Both teams of a fixture played last season in the
division. Both have played at least ``min_matches`` this season. One team's shrunk goal difference
is at least ``min_gd_gap`` more than its opponent's. That team's points per match this season are
fewer than its opponent's. The bet is one unit on that team to win, at the best price among the
individual bookmakers. Draws aren't bet. The forecast for the scoring checks is the mean odds across
the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_goal_difference_table import (
    Record,
    Tables,
)

MIN_MATCHES = 10  # the fewest league matches each team must have played this season
MIN_GD_GAP = 0.2  # the smallest gap in shrunk goal difference per match that the rule bets on
PRIOR_MATCHES = 14  # the weight of last season's record, in matches of this season
HOME, AWAY = 0, 2  # the home and the away outcomes
CENTURY = 100  # a season code gives each year as its last two digits


def previous_season(season: str) -> str:
    """The code of the season before ``season``.

    Args:
        season: A four-digit season code, such as "2324" for 2023/24.

    Returns:
        The code of the season before, such as "2223"; "0001" gives "9900".
    """
    start = int(season[:2])
    return f"{(start - 1) % CENTURY:02d}{start:02d}"


def shrunk(now: Record, before: Record, prior_matches: float) -> float:
    """This season's goal difference per match, shrunk toward last season's.

    Args:
        now: The team's record this season, with at least one match played.
        before: The team's record last season, with at least one match played.
        prior_matches: The weight of last season's record, in matches of this season.

    Returns:
        ``(n * now's goal difference per match + k * before's) / (n + k)``.
    """
    prior = before.goal_difference / before.played
    return (now.goal_difference + prior_matches * prior) / (now.played + prior_matches)


def favoured(
    home: tuple[Record, Record],
    away: tuple[Record, Record],
    min_matches: int,
    min_gd_gap: float,
    prior_matches: float,
) -> int | None:
    """The outcome to back when the shrunk goal difference and the table disagree, or None.

    Args:
        home: The home team's records this season and last season.
        away: The away team's records this season and last season.
        min_matches: The fewest matches each team must have played this season.
        min_gd_gap: The smallest gap in shrunk goal difference per match.
        prior_matches: The weight of last season's record, in matches of this season.

    Returns:
        ``HOME`` or ``AWAY`` for the team with the better shrunk goal difference and the
        fewer points per match, or None when a team has no record last season or the
        records do not disagree by the rule.
    """
    (home_now, home_before), (away_now, away_before) = home, away
    if min(home_before.played, away_before.played) == 0:
        return None
    if min(home_now.played, away_now.played) < min_matches:
        return None
    gd_gap = shrunk(home_now, home_before, prior_matches) - shrunk(
        away_now, away_before, prior_matches
    )
    points_gap = home_now.points / home_now.played - away_now.points / away_now.played
    if gd_gap >= min_gd_gap and points_gap < 0:
        return HOME
    if -gd_gap >= min_gd_gap and points_gap > 0:
        return AWAY
    return None


def records(match: betting.Match, tables: Tables, team: str) -> tuple[Record, Record]:
    """The records of ``team`` this season and last season in the division of ``match``.

    Args:
        match: The fixture.
        tables: The records read from the matches before the date.
        team: The home or the away team of the fixture.

    Returns:
        ``(this season's record, last season's record)``; each is empty when the team has
        no match in that season of the division.
    """
    last = tables.records.get((match.division, previous_season(match.season), team), Record())
    return tables.record(match, team), last


def forecast(
    match: betting.Match, tables: Tables, params: tuple[int, float, float]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        tables: The records read from the matches before the date.
        params: ``(min_matches, min_gd_gap, prior_matches)``.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    home, away = records(match, tables, match.home), records(match, tables, match.away)
    side = favoured(home, away, *params)
    bets: tuple[betting.Bet, ...] = ()
    if side is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Tables | None = None,
) -> tuple[list[betting.Forecast], Tables]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_matches``, ``min_gd_gap`` and
            ``prior_matches``.
        state: The :class:`Tables` read on the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``.
    """
    tables = state if state is not None else Tables()
    tables.read(history)
    rule = (
        int(params.get("min_matches", MIN_MATCHES)),
        float(params.get("min_gd_gap", MIN_GD_GAP)),
        float(params.get("prior_matches", PRIOR_MATCHES)),
    )
    forecasts = [fc for m in upcoming if (fc := forecast(m, tables, rule))]
    return forecasts, tables
