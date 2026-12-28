"""Back the draw of two draw-prone teams when a soft price beats Pinnacle's fair odds.

This revises :mod:`football_draw_excess_over_price`. That rule took its fair price from the mean
of all the bookmakers, and so it bet the prices that the mean was behind.

This rule makes the price check of :mod:`football_draws_pinnacle_value`. The best draw price among
the bookmakers other than Pinnacle must be above Pinnacle's fair draw odds. The rule then compares
the draws in the two teams' last ``window`` priced matches to the draws that the odds expected
(:meth:`football_draw_excess_over_price.Records.excess`). It keeps a bet only when there were more.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form.football_draw_excess_over_price import Records
from open_familyoffice.strategies.football.pricing import football_draws_pinnacle_value


def forecast(match: betting.Match, records: Records, min_edge: float) -> betting.Forecast | None:
    """The forecast and the draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        min_edge: The part by which the price must be above the fair odds, such as 0.02 for 2%.

    Returns:
        The forecast of :mod:`football_draws_pinnacle_value`, with its bet only when the teams
        have a draw excess, or None when no bookmaker has all three prices.
    """
    found = football_draws_pinnacle_value.forecast(match, min_edge)
    if found is None:
        return None
    # Only the sign of the excess counts here, so the fixture's own probability is set to 1.
    # pragma: no mutate, equivalent: a positive factor keeps the sign
    excess = records.excess(match, 1.0)  # pragma: no mutate
    if excess is not None and excess > 0.0:
        return found
    return replace(found, bets=())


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
        params: The strategy's parameters: ``window`` and ``min_edge``.
        state: The records of the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    min_edge = float(params["min_edge"])
    found = [forecast(m, records, min_edge) for m in upcoming]
    return [fc for fc in found if fc is not None], records
