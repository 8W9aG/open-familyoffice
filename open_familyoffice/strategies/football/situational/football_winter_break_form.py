"""Back the team in worse form before the winter break, in the first matches after it.

The claim is that after a winter break the odds lean too much on form before the break. So the
team in worse form is too long. A division's winter break is the first gap of at least
``min_break_days`` days between two of its match dates in a season. The later date must be in
December, January or February, and it is the break's end. A team's form is its points per
match over its last ``form_matches`` matches in the season before the break's end. A match is
in the first quarter after the break when both teams have played fewer than ``after_matches``
matches since the break's end. In such a match, the rule can bet one unit on the team in worse
form. It bets when that team's form is at least ``min_gap`` below its opponent's. The bet is at
the best price among the individual bookmakers. The forecast for the scoring checks is the
mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
    POINTS,
)

WINTER = (12, 1, 2)  # the months in which a break's end can fall


class Records:
    """Each team's results in each division's seasons, and each season's winter break."""

    def __init__(self, min_break_days: int) -> None:
        """Start with no matches read.

        Args:
            min_break_days: The least gap in days between two match dates that is a break.
        """
        self.min_break_days = min_break_days
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.results: defaultdict[tuple[str, str, str], list[tuple[date, int]]] = defaultdict(list)
        self.last: dict[tuple[str, str], date] = {}
        self.breaks: dict[tuple[str, str], date] = {}

    def break_end(self, match: betting.Match) -> date | None:
        """The end of the winter break of ``match``'s division and season.

        A break that ends on the match's own date is found from the matches read before it.

        Args:
            match: A match or a fixture.

        Returns:
            The first date of play after the break, or None when no break is known by then.
        """
        season = (match.division, match.season)
        if season in self.breaks:
            return self.breaks[season]
        last = self.last.get(season)
        if last is None or match.played.month not in WINTER:
            return None
        return match.played if (match.played - last).days >= self.min_break_days else None

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            season = (match.division, match.season)
            end = self.break_end(match)
            if end is not None:
                self.breaks[season] = end
            self.last[season] = match.played
            outcome = match.outcome
            if outcome is None:
                continue
            home, away = POINTS[outcome]
            self.results[(*season, match.home)].append((match.played, home))
            self.results[(*season, match.away)].append((match.played, away))
        self.seen = len(history)

    def form(self, match: betting.Match, team: str, end: date, matches: int) -> float | None:
        """The team's points per match over its last ``matches`` matches before ``end``.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            end: The end of the break.
            matches: How many matches the form covers.

        Returns:
            The mean points per match, or None when the team played fewer matches before ``end``.
        """
        results = self.results.get((match.division, match.season, team), [])
        before = [p for d, p in results if d < end]
        return statistics.fmean(before[-matches:]) if len(before) >= matches else None

    def since(self, match: betting.Match, team: str, end: date) -> int:
        """How many matches the team played in the division and season from ``end`` on.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            end: The end of the break.

        Returns:
            The count of the team's matches read on or after ``end``.
        """
        return sum(d >= end for d, _ in self.results.get((match.division, match.season, team), []))


def forecast(
    match: betting.Match, records: Records, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``form_matches``, ``after_matches`` and ``min_gap``.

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
    bets: tuple[betting.Bet, ...] = ()
    side = _side(match, records, params)
    if side is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
    return betting.Forecast(match.key, probs, bets)


def _side(match: betting.Match, records: Records, params: Mapping[str, Any]) -> int | None:
    """The outcome to back in ``match``, or None when the rule does not bet it.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``form_matches``, ``after_matches`` and ``min_gap``.

    Returns:
        HOME or AWAY for the team in worse form, or None.
    """
    end = records.break_end(match)
    if end is None:
        return None
    after = int(params["after_matches"])
    if any(records.since(match, t, end) >= after for t in (match.home, match.away)):
        return None
    form_matches = int(params["form_matches"])
    home = records.form(match, match.home, end, form_matches)
    away = records.form(match, match.away, end, form_matches)
    if home is None or away is None or abs(home - away) < float(params["min_gap"]):
        return None
    # pragma: no mutate, equivalent: with a positive min_gap a bet's forms never tie
    return HOME if home < away else AWAY  # pragma: no mutate


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_break_days``, ``form_matches``,
            ``after_matches`` and ``min_gap``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["min_break_days"]))
    records.read(history)
    found = [forecast(m, records, params) for m in upcoming]
    return [fc for fc in found if fc is not None], records
