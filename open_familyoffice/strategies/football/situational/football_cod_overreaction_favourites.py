"""Back a favourite in a bad month (Wheatcroft, 2020).

This revises :mod:`football_cod_overreaction`, and reuses its COD statistic, its log of played
matches and its bets. The parent bets on the home or the away team when its COD is below
``alpha``, at any price. This rule keeps a bet only when its price is at most ``max_odds``, so
that the team is still the favourite. The family's bets were mostly longshots, and the
favourite-longshot bias puts more of the bookmakers' margin on longshots. Draws aren't bet. The
forecast for the scoring checks is the parent's: the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_cod_overreaction as parent

MAX_ODDS = 2.0  # at most even money: a chance of 50% or more before the margin


def forecast(
    match: betting.Match, log: parent.Log, window: int, alpha: float, max_odds: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the COD statistic.
        alpha: A team is backed when its COD statistic is below this.
        max_odds: A bet is kept only when its best price is at most this.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    plain = parent.forecast(match, log, window, alpha)
    if plain is None:
        return None
    bets = tuple(bet for bet in plain.bets if bet.odds <= max_odds)
    return betting.Forecast(plain.match_key, plain.probs, bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], Any]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order; each call extends the last one's.
        upcoming: The date's blind fixtures.
        params: The strategy's parameters: ``window``, ``alpha`` and ``max_odds``.
        state: ``(matches read, log)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (len(history), log))``.
    """
    seen, log = state if state is not None else (0, {})
    for match in history[seen:]:
        parent.record(log, match)
    window = int(params.get("window", parent.WINDOW))
    alpha = float(params.get("alpha", parent.ALPHA))
    max_odds = float(params.get("max_odds", MAX_ODDS))
    forecasts = [
        fc for m in upcoming if (fc := forecast(m, log, window, alpha, max_odds)) is not None
    ]
    return forecasts, (len(history), log)
