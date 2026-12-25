"""Back a team in a bad month whose season had met its odds (Wheatcroft, 2020).

This revises :mod:`football_cod_overreaction_deciles`, and reuses its home and away cutoffs on
the COD statistic of the last ``window`` matches. It adds one condition on each bet. The team's
earlier matches of the season, before those ``window`` matches, give a second COD statistic: the
season's COD. A bet is kept only when the season's COD is at least ``season_min``. A team
needs ``min_prior`` earlier matches, each with prices, for a season's COD. A team without one is
not bet. The forecast for the scoring checks is the deciles rule's.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_cod_overreaction as parent
from open_familyoffice.strategies.football.situational import (
    football_cod_overreaction_deciles as deciles,
)

SEASON_MIN = 0.5  # the season before the month met its odds: COD at the median or above
MIN_PRIOR = 5  # the fewest earlier matches of the season that give a season's COD


def season_cod(played: Sequence[parent.Played], window: int, min_prior: int) -> float | None:
    """The COD statistic over a team's matches of the season before its last ``window``.

    Args:
        played: The team's matches of the season, oldest first.
        window: The number of last matches that the month's COD reads, which this one leaves out.
        min_prior: The fewest earlier matches that give a statistic.

    Returns:
        The COD statistic of all the earlier matches, or None when there are fewer than
        ``min_prior`` of them or one of them has no prices.
    """
    earlier = played[: max(len(played) - window, 0)]
    if len(earlier) < min_prior:
        return None
    return parent.cod(earlier, len(earlier))


def forecast(
    match: betting.Match,
    log: parent.Log,
    window: int,
    alpha_home: float,
    alpha_away: float,
    season_min: float,
    min_prior: int,
) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the month's COD statistic.
        alpha_home: The home team is a candidate when its month's COD is below this.
        alpha_away: The away team is a candidate when its month's COD is below this.
        season_min: A candidate is backed only when its season's COD is at least this.
        min_prior: The fewest earlier matches of the season that give a season's COD.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    plain = deciles.forecast(match, log, window, alpha_home, alpha_away)
    if plain is None:
        return None
    teams = {0: match.home, 2: match.away}
    bets = []
    for bet in plain.bets:
        # The deciles rule bets only a team with a month's COD, so the team's log is there.
        played = log[(match.division, match.season, teams[bet.outcome])]
        stat = season_cod(played, window, min_prior)
        if stat is not None and stat >= season_min:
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
        params: The strategy's parameters: ``window``, ``alpha_home``, ``alpha_away``,
            ``season_min`` and ``min_prior``.
        state: ``(matches read, log)`` from the last call, or None on the first.

    Returns:
        ``(forecasts, (len(history), log))``.
    """
    seen, log = state if state is not None else (0, {})
    for match in history[seen:]:
        parent.record(log, match)
    window = int(params.get("window", parent.WINDOW))
    alpha_home = float(params.get("alpha_home", deciles.ALPHA_HOME))
    alpha_away = float(params.get("alpha_away", deciles.ALPHA_AWAY))
    season_min = float(params.get("season_min", SEASON_MIN))
    min_prior = int(params.get("min_prior", MIN_PRIOR))
    forecasts = [
        fc
        for m in upcoming
        if (fc := forecast(m, log, window, alpha_home, alpha_away, season_min, min_prior))
        is not None
    ]
    return forecasts, (len(history), log)
