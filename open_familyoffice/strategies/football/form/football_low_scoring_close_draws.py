"""Back the draw between two low-scoring teams that the market sees as even.

This rule revises :mod:`open_familyoffice.strategies.football.pricing.football_low_scoring_draws`. That rule bet
the draw in every match between two low-scoring teams. The market priced most of the low
scoring, and the draw in a lopsided match is a longshot that the market makes too short. So
this rule also needs a close match, as
:mod:`open_familyoffice.strategies.football.pricing.football_close_match_draws` defines it. A team is low
scoring when its last ``window`` league matches in the division had at most ``max_goals`` goals
a match, scored plus conceded. A match is close when the market's home and away probabilities
differ by less than ``max_gap``. When both teams are low scoring and the match is close, the
rule bets one unit on the draw. The bet is at the best price among the individual bookmakers.
The forecast for the scoring checks is the market probabilities.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.pricing.football_low_scoring_draws import Records
from open_familyoffice.strategies.football.situational.football_season_start_reversion import DRAW


def forecast(
    match: betting.Match, records: Records, max_goals: float, max_gap: float
) -> betting.Forecast | None:
    """The market forecast and the draw bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        records: The records read from the matches before the date.
        max_goals: The most goals a match, scored plus conceded, of a low-scoring team.
        max_gap: The home and away probabilities must differ by less than this to bet.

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
    close = abs(probs[0] - probs[2]) < max_gap
    if (
        close
        and records.low_scoring(match, match.home, max_goals)
        and records.low_scoring(match, match.away, max_goals)
    ):
        book, prices = max(quotes, key=lambda bq: bq[1][DRAW])
        bets = (betting.Bet(DRAW, 1.0, book, prices[DRAW]),)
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
        params: The strategy's parameters: ``window``, ``max_goals`` and ``max_gap``.
        state: The :class:`Records` read on the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    records = state if state is not None else Records(int(params["window"]))
    records.read(history)
    max_goals = float(params["max_goals"])
    max_gap = float(params["max_gap"])
    found = [forecast(m, records, max_goals, max_gap) for m in upcoming]
    return [fc for fc in found if fc is not None], records
