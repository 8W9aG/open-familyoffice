"""Back the home team in the winter quarter: December, January and February.

The claim is that the home advantage is larger in winter. The causes are short cold days,
heavy pitches, long trips and a full fixture list. The bookmakers price about the same home
advantage in each month. Then the home team's odds are too long in winter. A unit bet is placed
on the home team of each match whose month is one of the ``span`` months from ``first_month``
(January is 1). The bet is at the best price among the individual bookmakers. Draws and away
teams aren't bet. The forecast for the scoring checks is the mean odds across the same
bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Collection, Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational.football_season_start_reversion import HOME

FIRST_MONTH = 12  # December, with January as 1
SPAN = 3  # December, January and February
MONTHS = frozenset((12, 1, 2))  # the months of FIRST_MONTH and SPAN


def months_from(first_month: int, span: int) -> frozenset[int]:
    """The months of a span that starts in ``first_month``, over the turn of the year.

    Args:
        first_month: The span's first month, with January as 1.
        span: The number of months in the span.

    Returns:
        The month numbers of the span, from 1 to 12.
    """
    return frozenset((first_month - 1 + i) % 12 + 1 for i in range(span))


def forecast(match: betting.Match, months: Collection[int]) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        months: The months whose matches the rule bets, with January as 1.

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
    if match.played.month not in months:
        return betting.Forecast(match.key, probs)  # no bet outside the months
    book, prices = max(quotes, key=lambda bq: bq[1][HOME])
    return betting.Forecast(match.key, probs, (betting.Bet(HOME, 1.0, book, prices[HOME]),))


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
        params: The strategy's parameters: ``first_month`` and ``span``.
        state: Unused; the rule keeps no state.

    Returns:
        ``(forecasts, None)``: a forecast for each fixture with prices.
    """
    del history, state  # the rule reads only the day's date and prices
    first_month = int(params.get("first_month", FIRST_MONTH))
    months = months_from(first_month, int(params.get("span", SPAN)))
    return [fc for m in upcoming if (fc := forecast(m, months)) is not None], None
