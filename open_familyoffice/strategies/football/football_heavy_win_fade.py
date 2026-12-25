"""Back the opponent of a team that won its last league match heavily.

The claim is that the odds overreact to a heavy win. So the big winner is too short in its
next match, and its opponent is too long. A team's previous match is its last match in the same
division and season before the match date. A heavy win is a win by at least ``min_margin``
goals. Sometimes only one team of a fixture had a heavy win in its previous match. Then the rule
bets one unit on the other team to win. The bet is at the best price among the individual
bookmakers. The forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1. The records and the pricing are those of
:mod:`football_heavy_defeat_rebound`, the mirror rule on heavy defeats.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_heavy_defeat_rebound import (
    Records,
    priced,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)


def won_big(records: Records, match: betting.Match, team: str, min_margin: int) -> bool:
    """Whether the team won its previous match by at least ``min_margin`` goals.

    Args:
        records: The records read from the matches before the date.
        match: A fixture of the team's division and season.
        team: The team's name.
        min_margin: The least winning margin in goals that is a heavy win.

    Returns:
        True for a heavy win. False for any other result, or when the team has no previous
        match in the division and season.
    """
    margin = records.margins.get((match.division, match.season, team))
    return margin is not None and margin >= min_margin


def side(match: betting.Match, records: Records, min_margin: int) -> int | None:
    """The outcome to back in ``match``, or None when the rule does not bet it.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        min_margin: The least winning margin in goals that is a heavy win.

    Returns:
        AWAY when only the home team had a heavy win, HOME when only the away team had one,
        or None.
    """
    home = won_big(records, match, match.home, min_margin)
    away = won_big(records, match, match.away, min_margin)
    if home == away:
        return None
    return AWAY if home else HOME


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
    found = [priced(m, side(m, records, min_margin)) for m in upcoming]
    return [fc for fc in found if fc is not None], records
