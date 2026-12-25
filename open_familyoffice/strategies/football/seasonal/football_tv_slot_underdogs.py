"""Back the underdog in league matches on a Friday or a Monday, the television slots.

The claim is that a televised match gets more recreational bets on the favourite. So
bookmakers shade the favourite's price, and the underdog's price is too long. A fixture is
in a television slot when its date is a Friday or a Monday. Its division must also have at
most ``max_matches`` fixtures on that date. The bound leaves out full rounds on public holidays.
The underdog is the team, home or away, with the lower mean-odds probability. The rule bets
one unit on the underdog to win at the best price among the individual bookmakers. The
forecast for the scoring checks is the mean odds across the same bookmakers, as
probabilities scaled to sum to 1. The forecast and the bet come from
:mod:`football_heavy_defeat_rebound`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

MAX_MATCHES = 2  # the most fixtures of a division on a television-slot date
SLOT_DAYS = frozenset({0, 4})  # Monday and Friday, with Monday as 0


def underdog(probs: tuple[float, float, float]) -> int | None:
    """The side, home or away, with the lower win probability.

    Args:
        probs: The ``(home, draw, away)`` probabilities.

    Returns:
        HOME or AWAY, or None when the two win probabilities are equal.
    """
    if probs[HOME] == probs[AWAY]:
        return None
    # pragma: no mutate, equivalent: the check above already returns for equal probabilities
    return HOME if probs[HOME] < probs[AWAY] else AWAY  # pragma: no mutate


def forecast(match: betting.Match, in_slot: bool) -> betting.Forecast | None:
    """The mean-odds forecast of one blind fixture, with a bet on the underdog in a slot.

    Args:
        match: The fixture, with only its pre-match odds.
        in_slot: Whether the fixture is in a television slot.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    base = rebound.priced(match, None)
    if base is None or not in_slot:
        return base
    return rebound.priced(match, underdog(base.probs))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, which the rule doesn't read.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``max_matches``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``: a forecast for each fixture with prices.
    """
    del history, state  # the rule reads only the day's fixtures and prices
    max_matches = int(params.get("max_matches", MAX_MATCHES))
    counts = Counter(m.division for m in upcoming)
    found = [
        forecast(m, m.played.weekday() in SLOT_DAYS and counts[m.division] <= max_matches)
        for m in upcoming
    ]
    return [fc for fc in found if fc is not None], None
