"""Back a team in a bad month against a team in a good one (Wheatcroft, 2020).

This revises :mod:`football_cod_overreaction`, and reuses its COD statistic and its log of
played matches. A unit bet is placed on the home or the away team when two conditions are true.
Its COD is below ``alpha``. The opponent's COD is above ``1 - alpha``. An opponent without a
COD statistic blocks the bet. The bet is at the best price among the individual bookmakers.
Draws aren't bet. The forecast for the scoring checks is the mean odds across the same
bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_cod_overreaction as parent

ALPHA = 0.25  # a quarter of the distribution on each side of the contrast


def forecast(
    match: betting.Match, log: parent.Log, window: int, alpha: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the COD statistic.
        alpha: A team is backed when its COD statistic is below this and the opponent's is
            above ``1 - alpha``.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    plain = parent.forecast(match, log, window, alpha)
    if plain is None:
        return None
    stats = {
        outcome: parent.cod(log.get((match.division, match.season, team), []), window)
        for outcome, team in ((0, match.home), (2, match.away))
    }
    bets = []
    for bet in plain.bets:
        other = stats[2 - bet.outcome]
        if other is not None and other > 1.0 - alpha:
            bets.append(bet)
    return betting.Forecast(plain.match_key, plain.probs, tuple(bets))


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
    alpha = float(params.get("alpha", ALPHA))
    forecasts = [fc for m in upcoming if (fc := forecast(m, log, window, alpha)) is not None]
    return forecasts, (len(history), log)
