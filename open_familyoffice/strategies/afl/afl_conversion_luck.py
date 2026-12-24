"""Back each month the AFL team with the worse luck in front of goal.

A team's scoring shots are its goals plus its behinds. The league's conversion is the points
over the scoring shots of all matches in the ``DAYS`` days before a month's first match date. A
team's luck in a match is its points minus its shots at that conversion, less the same number
for its opponent. Its record is the mean luck of its last ``window`` matches of the season. A
team with fewer matches has no record.

The records are made on the first match date of each calendar month, before that date's
matches. They hold for the whole month. The rule bets when the two teams of a match have
records at least ``min_gap`` points apart. It bets one unit on the team with the lower record,
at the opening price. The forecast for the scoring checks is the opening prices, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football

DAYS = 365  # the days of matches that give the league's conversion
BOOKS = ("PS", "B365")  # the opening price's bookmaker: Pinnacle, then bet365 from April 2018
HOME, AWAY = 0, 2  # the outcomes of the home team and of the away team


@dataclass
class Records:
    """The month's record of each team.

    Attributes:
        month: The ``(year, month)`` of the records, or None before the first.
        luck: Each team's mean luck a match, in points, by team name.
    """

    month: tuple[int, int] | None = None
    luck: dict[str, float] = field(default_factory=dict)


def conversion(history: Sequence[betting.Match], day: date) -> float | None:
    """The league's points for each scoring shot, over the :data:`DAYS` days before ``day``.

    Args:
        history: The matches before the date, in order.
        day: The date.

    Returns:
        The points over the scoring shots, or None when there are no shots.
    """
    points = shots = 0
    for m in reversed(history):
        if m.played < day - timedelta(days=DAYS):
            break
        if m.home_shots is None or m.away_shots is None:
            continue
        points += (m.home_goals or 0) + (m.away_goals or 0)
        shots += m.home_shots + m.away_shots
    return points / shots if shots else None


def records(
    history: Sequence[betting.Match], day: date, season: str, window: int
) -> dict[str, float]:
    """Each team's mean luck over its last ``window`` matches of the season.

    Args:
        history: The matches before the date, in order.
        day: The date.
        season: The date's season, such as ``"2024"``.
        window: The number of last matches in a record.

    Returns:
        The mean luck in points a match, by team name. A team with fewer than ``window``
        matches with scoring shots in the season is not in it.
    """
    rate = conversion(history, day)
    if rate is None:
        return {}
    found: dict[str, list[float]] = {}
    for m in reversed(history):
        if m.season != season:
            break
        if (m.home_goals is None or m.away_goals is None
                or m.home_shots is None or m.away_shots is None):  # fmt: skip
            continue
        luck = m.home_goals - m.away_goals - rate * (m.home_shots - m.away_shots)
        found.setdefault(m.home, []).append(luck)
        found.setdefault(m.away, []).append(-luck)
    return {t: statistics.fmean(v[:window]) for t, v in found.items() if len(v) >= window}


def forecast(
    match: betting.Match, luck: Mapping[str, float], min_gap: float
) -> betting.Forecast | None:
    """The opening-price forecast and the bet of one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        luck: Each team's record for the month.
        min_gap: The least gap between the two records for a bet, in points a match.

    Returns:
        The forecast, with a bet on the team with the lower record when the gap is wide
        enough. None when no bookmaker has both prices.
    """
    quotes = ((book, match.quote(book, football.PRE)) for book in BOOKS)
    # The empty name is never read: with no prices, there is no forecast.
    found = ((b, q) for b, q in quotes if q is not None)
    book, prices = next(found, ("", None))  # pragma: no mutate, equivalent
    if prices is None:
        return None
    home, away = 1.0 / prices[0], 1.0 / prices[1]
    probs = (home / (home + away), 0.0, away / (home + away))
    bets: tuple[betting.Bet, ...] = ()
    if match.home in luck and match.away in luck:
        gap = luck[match.home] - luck[match.away]
        if abs(gap) >= min_gap:
            outcome, price = (AWAY, prices[1]) if gap > 0 else (HOME, prices[0])
            bets = (betting.Bet(outcome, 1.0, book, price),)
    return betting.Forecast(match.key, probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``window`` and ``min_gap``.
        state: The month's records from the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    kept = state if state is not None else Records()
    if not upcoming:
        return [], kept
    day, season = upcoming[0].played, upcoming[0].season
    if (month := (day.year, day.month)) != kept.month:
        kept = Records(month, records(history, day, season, int(params["window"])))
    found = [forecast(m, kept.luck, float(params["min_gap"])) for m in upcoming]
    return [fc for fc in found if fc is not None], kept
