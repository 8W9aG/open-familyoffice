"""Back a division's draws for a month after its draws paid over the last twelve months.

The claim is that the draw error of a division persists. When its flat draw bets returned
more than 0 over the last twelve months, its draws pay again in the next month. A match's
draw return is ``price - 1`` when it was drawn and ``-1`` when it was not. The price is the
best draw price among the individual bookmakers. For a fixture of calendar month M, the
window is the ``window_months`` calendar months before M. The window must hold at least
``min_matches`` played matches of the division with a price. When their mean draw return is
above ``min_return``, the rule bets one unit on the draw, at the same best price. Home and
away wins aren't bet. The forecast for the scoring checks is the mean odds across the same
bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_draws_other_divisions import EVERY_MATCH
from open_familyoffice.strategies.football.pricing import football_close_match_draws

DRAW = football_close_match_draws.DRAW
MONTHS_A_YEAR = 12


def month_index(match: betting.Match) -> int:
    """The match's calendar month as one count of months.

    Args:
        match: A match.

    Returns:
        ``year * 12 + month - 1``, so that consecutive months differ by 1.
    """
    return match.played.year * MONTHS_A_YEAR + match.played.month - 1


def draw_bet(match: betting.Match) -> betting.Forecast | None:
    """The mean-odds forecast with a draw bet at the best price, as the base rule makes it.

    Args:
        match: A match, with its pre-match odds.

    Returns:
        The forecast with one draw bet, or None when no bookmaker has all three prices.
    """
    return football_close_match_draws.forecast(match, EVERY_MATCH)


class Records:
    """Each division's count of priced, played matches and sum of draw returns by month."""

    def __init__(self) -> None:
        """Start with no matches read."""
        # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
        self.seen = 0  # pragma: no mutate
        self.count: defaultdict[tuple[str, int], int] = defaultdict(int)
        self.total: defaultdict[tuple[str, int], float] = defaultdict(float)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order; each call extends the last one.
        """
        for match in history[self.seen :]:
            outcome = match.outcome
            fc = draw_bet(match)
            if outcome is None or fc is None:
                continue
            key = (match.division, month_index(match))
            self.count[key] += 1
            self.total[key] += fc.bets[0].odds - 1.0 if outcome == DRAW else -1.0
        self.seen = len(history)

    def window(self, division: str, month: int, months: int) -> tuple[int, float]:
        """The count and the sum of draw returns over the months before ``month``.

        Args:
            division: The division's code.
            month: The fixture's month, from :func:`month_index`.
            months: The count of calendar months in the window.

        Returns:
            ``(matches, sum of draw returns)`` over months ``month - months`` to ``month - 1``.
        """
        keys = [(division, m) for m in range(month - months, month)]
        return sum(self.count.get(k, 0) for k in keys), sum(self.total.get(k, 0.0) for k in keys)


def signal(match: betting.Match, records: Records, params: Mapping[str, Any]) -> bool:
    """Whether the rule backs the draw in ``match``.

    Args:
        match: The fixture.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``window_months``, ``min_matches``, ``min_return``.

    Returns:
        True when the window has enough matches and their mean draw return is above
        ``min_return``.
    """
    months = int(params["window_months"])
    count, total = records.window(match.division, month_index(match), months)
    if count < int(params["min_matches"]):
        return False
    return total / count > float(params["min_return"])


def forecast(
    match: betting.Match, records: Records, params: Mapping[str, Any]
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        params: The strategy's parameters: ``window_months``, ``min_matches``, ``min_return``.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    fc = draw_bet(match)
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
        params: The strategy's parameters: ``window_months``, ``min_matches``, ``min_return``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records()
    records.read(history)
    found = [forecast(m, records, params) for m in upcoming]
    return [fc for fc in found if fc is not None], records
