"""Back the favourite of the match in a bad month (a revision of Wheatcroft, 2020).

This revises :mod:`football_cod_overreaction_favourites`, and reuses the COD statistic, the log
of played matches and the bets of :mod:`football_cod_overreaction`. That revision keeps a bet only
when its best price is at most 2.0. This rule keeps a bet only when the team is the favourite of
the match. The team's best price must be strictly shorter than the opponent's best price. So it
also bets on a favourite in a close match. Its price is above 2.0, because the draw takes part
of the chance. When the two best prices are equal, it does not bet. Draws aren't bet. The
forecast for the scoring checks is the parent's: the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_cod_overreaction as parent


def forecast(
    match: betting.Match, log: parent.Log, window: int, alpha: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the COD statistic.
        alpha: A team is backed when its COD statistic is below this.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    plain = parent.forecast(match, log, window, alpha)
    best = parent.best_prices(match)
    # pragma: no mutate, equivalent: the same books give both, so both are None or neither is
    if plain is None or best is None:  # pragma: no mutate
        return None
    # The bet's outcome is 0 (home) or 2 (away), so 2 - outcome is the opponent.
    bets = tuple(bet for bet in plain.bets if best[bet.outcome] < best[2 - bet.outcome])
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
        params: The strategy's parameters: ``window`` and ``alpha``.
        state: ``(matches read, log)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (len(history), log))``.
    """
    seen, log = state if state is not None else (0, {})
    for match in history[seen:]:
        parent.record(log, match)
    window = int(params.get("window", parent.WINDOW))
    alpha = float(params.get("alpha", parent.ALPHA))
    forecasts = [fc for m in upcoming if (fc := forecast(m, log, window, alpha)) is not None]
    return forecasts, (len(history), log)
