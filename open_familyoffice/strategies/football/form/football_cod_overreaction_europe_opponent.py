"""Back the opponent of a team in a bad month (a revision of Wheatcroft, 2020).

This revises :mod:`football_cod_overreaction` on six divisions outside England, and reuses its
COD statistic, its log of played matches and its best prices. The parent backs a team when its
COD is below ``alpha``. Its bets had a closing line value near -2%: the team's price went on
lengthening before kickoff. So this rule takes the other side. When the COD of one team is
below ``alpha``, it bets one unit on the other team to win. The bet is at the best price among
the individual bookmakers. When the COD of both teams is below ``alpha``, it does not bet. An
opponent with no COD, such as one with too few matches, is bet. Draws aren't bet. The forecast
for the scoring checks is the parent's: the mean odds across the same bookmakers, as
probabilities scaled to sum to 1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football.situational import football_cod_overreaction as parent


def forecast(
    match: betting.Match, log: parent.Log, window: int, alpha: float
) -> betting.Forecast | None:
    """The mean-odds forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the COD statistic.
        alpha: The opponent of a team whose COD statistic is below this is backed.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    plain = parent.forecast(match, log, window, alpha)
    if plain is None:
        return None
    if len(plain.bets) != 1:  # no team, or both teams, in a bad month
        return betting.Forecast(plain.match_key, plain.probs)
    outcome = 2 - plain.bets[0].outcome  # the other team: home 0 <-> away 2
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    book, prices = max(quotes, key=lambda bq: bq[1][outcome])
    bet = betting.Bet(outcome, 1.0, book, prices[outcome])
    return betting.Forecast(plain.match_key, plain.probs, (bet,))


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
