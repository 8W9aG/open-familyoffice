"""Bet against a strong favourite in the first round after an international break.

The claim is that a big club sends most of its first team to the national teams. So after an
international break, a strong favourite wins less often than its price says. A division's
match dates read before a fixture give the division's last date of play in the season. A
fixture is after a break when its date is at least ``min_gap_days`` days after that last
date. Its month must not be December, January or February. Those months hold the winter
breaks, when the national teams do not play. The break's end is the first date of play after
the gap. A fixture is in the first round after the break when its date is at most
``round_days`` days after the break's end. In such a fixture, the rule bets one unit against
a team whose market probability is at least ``min_prob``. The unit is split over the draw and
the other team at their best prices. So the bet pays the same whichever of the two comes. The
market probabilities and the forecast for the scoring checks are the mean odds across the
individual bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_mid_priced_fade import (
    EVERY_MATCH,
    dutch,
)
from open_familyoffice.strategies.football.pricing.football_close_match_draws import (
    forecast as market_forecast,
)
from open_familyoffice.strategies.football.seasonal.football_winter_home import MONTHS as WINTER
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

MIN_GAP_DAYS = 12  # a break: a gap of at least this many days between two match dates.
ROUND_DAYS = 3  # the first round: the fixtures at most this many days after a break's end.
MIN_PROB = 0.6  # the least market probability of a favourite that the rule bets against.


class Breaks:
    """Each division's last date of play in a season, and the end of its latest break."""

    def __init__(self, min_gap_days: int) -> None:
        """Start with no matches read.

        Args:
            min_gap_days: The least gap in days between two match dates that is a break.
        """
        self.min_gap_days = min_gap_days
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.last: dict[tuple[str, str], date] = {}
        self.ends: dict[tuple[str, str], date] = {}

    def is_end(self, match: betting.Match) -> bool:
        """Whether ``match``'s date is the first date of play after a break.

        Args:
            match: A match or a fixture.

        Returns:
            True when the division played earlier in the season, at least ``min_gap_days``
            days before the match, and the match is not in December, January or February.
        """
        last = self.last.get((match.division, match.season))
        if last is None or match.played.month in WINTER:
            return False
        return (match.played - last).days >= self.min_gap_days

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            season = (match.division, match.season)
            if self.is_end(match):
                self.ends[season] = match.played
            self.last[season] = match.played
        self.seen = len(history)

    def after_break(self, match: betting.Match, round_days: int) -> bool:
        """Whether ``match`` is in the first round after a break.

        A break that ends on the fixture's own date is found from the matches read before it.

        Args:
            match: The fixture.
            round_days: The most days after the break's end that a fixture is in the round.

        Returns:
            True when the fixture's date is at most ``round_days`` days after a break's end.
        """
        if self.is_end(match):
            return True
        # A break read from history ended before the fixture's date, so the gap is positive.
        end = self.ends.get((match.division, match.season))
        return end is not None and (match.played - end).days <= round_days


def forecast(
    match: betting.Match, breaks: Breaks, round_days: int, min_prob: float
) -> betting.Forecast | None:
    """The market forecast and the bets against the favourite of one fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        breaks: The break ends read from the matches before the date.
        round_days: The most days after a break's end that a fixture is in the first round.
        min_prob: The least market probability of a favourite that the rule bets against.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices. The
        forecast has no bets outside the first round after a break, or without a favourite.
    """
    fc = market_forecast(match, EVERY_MATCH)
    if fc is None:
        return None
    plain = betting.Forecast(fc.match_key, fc.probs)
    if not breaks.after_break(match, round_days):
        return plain
    # pragma: no mutate, equivalent: with min_prob above 0.5 only one team can reach it
    favourites = [s for s in (HOME, AWAY) if fc.probs[s] >= min_prob]  # pragma: no mutate
    if not favourites:
        return plain
    return betting.Forecast(fc.match_key, fc.probs, dutch(match, favourites[0]))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Breaks | None = None,
) -> tuple[list[betting.Forecast], Breaks]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_gap_days``, ``round_days`` and ``min_prob``.
        state: The :class:`Breaks` read on the last call, or None on the first.

    Returns:
        ``(forecasts, breaks)``: a forecast for each fixture with prices.
    """
    breaks = state if state is not None else Breaks(int(params.get("min_gap_days", MIN_GAP_DAYS)))
    breaks.read(history)
    round_days = int(params.get("round_days", ROUND_DAYS))
    min_prob = float(params.get("min_prob", MIN_PROB))
    found = [forecast(m, breaks, round_days, min_prob) for m in upcoming]
    return [fc for fc in found if fc is not None], breaks
