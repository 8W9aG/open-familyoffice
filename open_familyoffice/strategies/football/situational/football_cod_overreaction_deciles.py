"""Back a home team in a bad month more widely than an away team (Wheatcroft, 2020).

This revises :mod:`football_cod_overreaction`, and reuses its COD statistic and its log of
played matches. The home team and the away team each have their own COD cutoff. A unit bet is
placed on the home team when its COD is below ``alpha_home``. A unit bet is placed on the away
team when its COD is below ``alpha_away``. The bet is at the best price among the individual
bookmakers. Draws aren't bet. The forecast for the scoring checks is the mean odds across the
same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_cod_overreaction as parent

ALPHA_HOME = 0.3  # the paper's lowest three COD deciles for the home team
ALPHA_AWAY = 0.2  # the paper's lowest two COD deciles for the away team


def forecast(
    match: betting.Match, log: parent.Log, window: int, alpha_home: float, alpha_away: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the COD statistic.
        alpha_home: The home team is backed when its COD statistic is below this.
        alpha_away: The away team is backed when its COD statistic is below this.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    # The wider cutoff gives every candidate bet. Each bet then must be below its own side's.
    # The parent bets only a team with a COD, so the team's log is always there.
    plain = parent.forecast(match, log, window, max(alpha_home, alpha_away))
    if plain is None:
        return None
    cutoffs = {0: (match.home, alpha_home), 2: (match.away, alpha_away)}
    bets = []
    for bet in plain.bets:
        team, alpha = cutoffs[bet.outcome]
        stat = parent.cod(log[(match.division, match.season, team)], window)
        if stat is not None and stat < alpha:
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
        params: The strategy's parameters: ``window``, ``alpha_home`` and ``alpha_away``.
        state: ``(matches read, log)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (len(history), log))``.
    """
    seen, log = state if state is not None else (0, {})
    for match in history[seen:]:
        parent.record(log, match)
    window = int(params.get("window", parent.WINDOW))
    alpha_home = float(params.get("alpha_home", ALPHA_HOME))
    alpha_away = float(params.get("alpha_away", ALPHA_AWAY))
    forecasts = [
        fc for m in upcoming if (fc := forecast(m, log, window, alpha_home, alpha_away)) is not None
    ]
    return forecasts, (len(history), log)
