"""Back the team in danger of relegation in a sensitive last-day match.

The source is Elaad, Kantor and Krumer (2018). A match is sensitive when three things are true.
It is team A's last match of the season. Team A can still be relegated and can still stay up.
The result changes nothing for team B: team B can't be relegated and can't reach the top places.
The rule builds each division's table for the season from the earlier results. A win gets 3
points and a draw 1 point. Point deductions aren't in the data. A level total
counts as possible both ways, because the rule doesn't apply the tie-breaks. A unit bet is placed
on team A to win, at the best price among the individual bookmakers. The forecast for the scoring
checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.

The parameters give the relegated teams as ``<division>_relegated``, or as
``<division>_<teams>_relegated`` for a season with that many teams. They give the top places as
``<division>_top``. A division with no ``_relegated`` gets forecasts but no bets.
"""

from __future__ import annotations

import dataclasses
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

ROUNDS_LEFT = 1  # team A's matches left, with this one: 1 is its last match
WIN = 3  # the points for a win
HOME, AWAY = 0, 2  # the outcome indexes of a home win and an away win


@dataclasses.dataclass(frozen=True)
class Table:
    """One division's table for one season, before a match date.

    Attributes:
        points: Each team's points.
        left: Each team's matches left in the season.
    """

    points: Mapping[str, int]
    left: Mapping[str, int]

    def highest(self, team: str) -> int:
        """The team's highest final total: its points and a win in each match left.

        Args:
            team: The team.

        Returns:
            The team's points, with 3 more for each match it has left.
        """
        return self.points[team] + WIN * self.left[team]

    def can_drop(self, team: str, relegated: int) -> bool:
        """Whether the team can still finish in the bottom ``relegated`` places.

        Args:
            team: The team.
            relegated: The number of teams relegated.

        Returns:
            True when enough other teams can finish level with or above the team's points.
        """
        floor = self.points[team]
        reach = sum(1 for t in self.points if t != team and self.highest(t) >= floor)
        return reach >= len(self.points) - relegated

    def can_stay(self, team: str, relegated: int) -> bool:
        """Whether the team can still finish above the bottom ``relegated`` places.

        Args:
            team: The team.
            relegated: The number of teams relegated.

        Returns:
            True when too few other teams finish above the team's highest total for certain.
        """
        ceiling = self.highest(team)
        above = sum(1 for t, p in self.points.items() if t != team and p > ceiling)
        return above < len(self.points) - relegated

    def out_of_top(self, team: str, top: int) -> bool:
        """Whether at least ``top`` other teams finish above the team for certain.

        Args:
            team: The team.
            top: The number of top places.

        Returns:
            True when the team can't reach the top places.
        """
        ceiling = self.highest(team)
        return sum(1 for t, p in self.points.items() if t != team and p > ceiling) >= top


def table(history: Sequence[betting.Match], division: str, season: str) -> Table:
    """The table of one division and season from the played matches in ``history``.

    Args:
        history: The matches before the date, of any division and season.
        division: The division code.
        season: The season code.

    Returns:
        The table. Each team plays every other team at home and away.
    """
    points: dict[str, int] = {}
    played: dict[str, int] = {}
    for m in history:
        if m.division != division or m.season != season or m.outcome is None:
            continue
        for team in (m.home, m.away):
            points.setdefault(team, 0)
            played[team] = played.get(team, 0) + 1
        if m.outcome == HOME:
            points[m.home] += WIN
        elif m.outcome == AWAY:
            points[m.away] += WIN
        else:
            points[m.home] += 1
            points[m.away] += 1
    matches = 2 * (len(points) - 1)
    return Table(points, {t: matches - played[t] for t in points})


def team_a(
    standing: Table, match: betting.Match, relegated: int, top: int, rounds: int
) -> int | None:
    """The outcome index of the team in danger in a sensitive match, or None.

    Args:
        standing: The table before the match.
        match: The fixture.
        relegated: The number of teams relegated.
        top: The top places that team B must be unable to reach.
        rounds: The most matches that team A may have left, this one included.

    Returns:
        :data:`HOME` or :data:`AWAY` for team A, or None when the match isn't sensitive.
    """
    if match.home not in standing.points or match.away not in standing.points:
        return None
    for a, b, outcome in ((match.home, match.away, HOME), (match.away, match.home, AWAY)):
        danger = (
            standing.left[a] <= rounds
            and standing.can_drop(a, relegated)
            and standing.can_stay(a, relegated)
        )
        if danger and not standing.can_drop(b, relegated) and standing.out_of_top(b, top):
            return outcome
    return None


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
        teams = len(standing.points)
        default = params.get(f"{m.division}_relegated")
        relegated = params.get(f"{m.division}_{teams}_relegated", default)
        if relegated is not None:
            top = int(params.get(f"{m.division}_top", 0))
            outcome = team_a(standing, m, int(relegated), top, rounds)
            if outcome is not None:
                book, prices = max(quotes, key=lambda bq: bq[1][outcome])
                bets = (betting.Bet(outcome, 1.0, book, prices[outcome]),)
        forecasts.append(betting.Forecast(m.key, mean_probs(quotes), bets))
    return forecasts, None


Prices = tuple[float, float, float]


def mean_probs(quotes: Sequence[tuple[str, Prices]]) -> Prices:
    """The mean implied probabilities across the bookmakers, scaled to sum to 1.

    Args:
        quotes: Each bookmaker's code and its three prices ``(H, D, A)``.

    Returns:
        The home, draw and away probabilities.
    """
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    return mean[0] / total, mean[1] / total, mean[2] / total
