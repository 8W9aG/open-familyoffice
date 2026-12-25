"""Back the away team for a season after a division's recent away share was high.

The claim is that the bookmakers price a division's away teams from its long-run home
advantage. They follow a lasting change in it slowly. A division's seasons are put in the order
of their first match. A season's away share is the share of its played matches that the away
team won. It counts only when the season has at least ``min_matches`` played matches. For a
fixture of season S, R is the last ``recent`` seasons before S, and E is the seasons before R.
The rule backs the away team when three conditions are true. Every season of R has a share.
At least ``min_seasons`` seasons of E have a share. The mean share of R is at least ``min_gap``
above the mean share of E. The bet is at the best price among the individual bookmakers. The
forecast for the scoring checks is the mean odds across the same bookmakers, as probabilities
scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_low_home_share_away import Records
from open_familyoffice.strategies.football.situational import football_midweek_away

AWAY = 2  # the outcome index of an away win


class AwayRecords(Records):
    """Each division's seasons in order, with each season's played and away-won matches."""

    def __init__(self) -> None:
        """Start with no matches read."""
        super().__init__()
        self.away_won: defaultdict[tuple[str, str], int] = defaultdict(int)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            self.away_won[(match.division, match.season)] += match.outcome == AWAY
        super().read(history)

    def away_share(self, division: str, season: str, min_matches: int) -> float | None:
        """The away share of one season of a division.

        Args:
            division: The division's code.
            season: The season's code.
            min_matches: The least count of played matches that gives a share.

        Returns:
            The share of played matches that the away team won, or None with too few matches.
        """
        played = self.played.get((division, season), 0)
        return self.away_won[(division, season)] / played if played >= min_matches else None


def signal(match: betting.Match, records: AwayRecords, params: Mapping[str, Any]) -> bool:
    """Whether the rule backs the away team in ``match``.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``min_matches``, ``recent``, ``min_seasons`` and
            ``min_gap``.

    Returns:
        True when the mean away share of the last ``recent`` seasons is at least ``min_gap``
        above the mean of the earlier seasons' shares, with enough seasons.
    """
    recent = int(params["recent"])
    seasons = records.before(match)
    if len(seasons) <= recent:  # E needs at least one season, or its mean is not defined
        return False
    min_matches = int(params["min_matches"])
    last = [records.away_share(match.division, s, min_matches) for s in seasons[-recent:]]
    earlier = [records.away_share(match.division, s, min_matches) for s in seasons[:-recent]]
    shares = [s for s in earlier if s is not None]
    if None in last or len(shares) < int(params["min_seasons"]):
        return False
    gap = statistics.fmean(s for s in last if s is not None) - statistics.fmean(shares)
    return gap >= float(params["min_gap"])


def forecast(
    match: betting.Match, records: AwayRecords, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        params: The strategy's parameters, as :func:`signal` reads them.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # All seven weekdays make the midweek rule bet the away team in every match; the signal
    # then filters.
    # pragma: no mutate, equivalent: no weekday is above 6, so a last day of 7 bets the same
    fc = football_midweek_away.forecast(match, 0, 6)  # pragma: no mutate
    if fc is None or signal(match, records, params):
        return fc
    return betting.Forecast(fc.match_key, fc.probs)  # no bet without the signal


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: AwayRecords | None = None,
) -> tuple[list[betting.Forecast], AwayRecords]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters, as :func:`signal` reads them.
        state: The :class:`AwayRecords` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else AwayRecords()
    records.read(history)
    found = [forecast(m, records, params) for m in upcoming]
    return [fc for fc in found if fc is not None], records
