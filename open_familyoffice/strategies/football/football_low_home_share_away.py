"""Back the away team for a season after a division's home share was low.

The claim is that the home advantage in a division moves from season to season, and that the
bookmakers price the movement slowly. A division's seasons are put in the order of their first
match. A season's home share is the share of its played matches that the home team won. It
counts only when the season has at least ``min_matches`` played matches. For a fixture of
season S, P is the division's last season before S. The rule backs the away team when P's home
share is at least ``min_gap`` below the mean share of the seasons before P. At least
``min_seasons`` of those seasons must have a home share. The bet is at the best price among
the individual bookmakers. The forecast for the scoring checks is the mean odds across the same
bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_midweek_away
from open_familyoffice.strategies.football.situational.football_season_start_reversion import HOME


class Records:
    """Each division's seasons in order, with each season's played and home-won matches."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.order: defaultdict[str, list[str]] = defaultdict(list)
        self.played: defaultdict[tuple[str, str], int] = defaultdict(int)
        self.home_won: defaultdict[tuple[str, str], int] = defaultdict(int)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            seasons = self.order[match.division]
            if match.season not in seasons:
                seasons.append(match.season)
            outcome = match.outcome
            if outcome is None:
                continue
            self.played[(match.division, match.season)] += 1
            self.home_won[(match.division, match.season)] += outcome == HOME
        self.seen = len(history)

    def share(self, division: str, season: str, min_matches: int) -> float | None:
        """The home share of one season of a division.

        Args:
            division: The division's code.
            season: The season's code.
            min_matches: The least count of played matches that gives a share.

        Returns:
            The share of played matches that the home team won, or None with too few matches.
        """
        played = self.played.get((division, season), 0)
        return self.home_won[(division, season)] / played if played >= min_matches else None

    def before(self, match: betting.Match) -> list[str]:
        """The division's seasons before the fixture's season, in order.

        Args:
            match: A fixture.

        Returns:
            Every season read before the fixture's own season. When the fixture's season was
            not read yet, it is the first match of its season, and all seasons read come before.
        """
        seasons = self.order.get(match.division, [])
        if match.season in seasons:
            return seasons[: seasons.index(match.season)]
        return list(seasons)


def signal(match: betting.Match, records: Records, params: Mapping[str, Any]) -> bool:
    """Whether the rule backs the away team in ``match``.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``min_matches``, ``min_seasons`` and ``min_gap``.

    Returns:
        True when the last season's home share is at least ``min_gap`` below the mean of the
        earlier seasons' shares, with enough seasons.
    """
    seasons = records.before(match)
    if not seasons:
        return False
    min_matches = int(params["min_matches"])
    last = records.share(match.division, seasons[-1], min_matches)
    earlier = [records.share(match.division, s, min_matches) for s in seasons[:-1]]
    shares = [s for s in earlier if s is not None]
    if last is None or len(shares) < int(params["min_seasons"]):
        return False
    return last <= statistics.fmean(shares) - float(params["min_gap"])


def forecast(
    match: betting.Match, records: Records, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``min_matches``, ``min_seasons`` and ``min_gap``.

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
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_matches``, ``min_seasons`` and ``min_gap``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    found = [forecast(m, records, params) for m in upcoming]
    return [fc for fc in found if fc is not None], records
