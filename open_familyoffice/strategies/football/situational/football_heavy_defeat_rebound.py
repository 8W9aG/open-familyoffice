"""Back the team that lost its last league match heavily, in its next match.

The claim is that the odds overreact to a heavy defeat, so the beaten team is too long in its
next match. A team's previous match is its last match in the same division and season before
the match date. A heavy defeat is a loss by at least ``min_margin`` goals. When exactly one
team of a fixture had a heavy defeat in its previous match, the rule bets one unit on that team
to win. The bet is at the best price among the individual bookmakers. The forecast for the
scoring checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


class Records:
    """The goal margin of each team's last match in each division and season."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.margins: dict[tuple[str, str, str], int] = {}

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            if match.home_goals is None or match.away_goals is None:
                continue
            margin = match.home_goals - match.away_goals
            self.margins[(match.division, match.season, match.home)] = margin
            self.margins[(match.division, match.season, match.away)] = -margin
        self.seen = len(history)

    def beaten(self, match: betting.Match, team: str, min_margin: int) -> bool:
        """Whether the team lost its previous match by at least ``min_margin`` goals.

        Args:
            match: A fixture of the team's division and season.
            team: The team's name.
            min_margin: The least losing margin in goals that is a heavy defeat.

        Returns:
            True for a heavy defeat. False for any other result, or when the team has no
            previous match in the division and season.
        """
        margin = self.margins.get((match.division, match.season, team))
        return margin is not None and margin <= -min_margin


def _side(match: betting.Match, records: Records, min_margin: int) -> int | None:
    """The outcome to back in ``match``, or None when the rule does not bet it.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        min_margin: The least losing margin in goals that is a heavy defeat.

    Returns:
        HOME or AWAY for the only team with a heavy defeat, or None.
    """
    home = records.beaten(match, match.home, min_margin)
    away = records.beaten(match, match.away, min_margin)
    if home == away:
        return None
    return HOME if home else AWAY


def forecast(match: betting.Match, records: Records, min_margin: int) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        min_margin: The least losing margin in goals that is a heavy defeat.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    return priced(match, _side(match, records, min_margin))


def priced(match: betting.Match, side: int | None) -> betting.Forecast | None:
    """The mean-odds forecast of one blind fixture, with one unit on ``side`` at the best price.

    Args:
        match: The fixture, with only its pre-match odds.
        side: HOME, DRAW or AWAY to bet one unit on, or None for no bet.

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
    if side is not None:
        book, prices = max(quotes, key=lambda bq: bq[1][side])
        bets = (betting.Bet(side, 1.0, book, prices[side]),)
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
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``min_margin``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    min_margin = int(params["min_margin"])
    found = [forecast(m, records, min_margin) for m in upcoming]
    return [fc for fc in found if fc is not None], records
