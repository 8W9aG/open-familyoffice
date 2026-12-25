"""Back a strong favourite only when it was a big club of its division last season.

In SP1's research report, strong favourites at Pinnacle's close returned more for the big Spanish
clubs than for the other clubs. This rule tests the same split in the other divisions. The big
clubs of a division's season come from :class:`Tables`, read from the played matches before the
date. There are no big clubs before the season's first round is played. The first round is played
when a club has played :data:`ROUND_PLAYED` matches of the season. Then take the clubs that played
in the season and in the division's season before. Order them by points, then goal difference,
then goals scored, in the table of the season before. The first ``top`` are the big clubs.

Pinnacle's pre-match odds, as probabilities scaled to sum to 1, give the fair probabilities. The
rule bets one unit on a big club when its fair probability is above ``min_prob``. The club can be
the home or the away team. The bet is at Pinnacle's own pre-match price. A draw is never bet. There
is no bet when Pinnacle's prices are missing. There is also no bet on a match played on or after
:data:`PINNACLE_STALE_FROM`. The forecast for the scoring checks is Pinnacle's fair probabilities.
When Pinnacle has no prices, it is the mean-odds forecast of :mod:`football_favourites_best_price`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.pricing import (
    football_favourites_best_price as best_price,
)
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    REFERENCE,
    fair_probs,
)
from open_familyoffice.strategies.football.situational.football_promoted_away_start import previous

DEFAULT_MIN_PROB = 0.6  # the fair probability above which a team is a strong favourite
DEFAULT_TOP = 3  # the number of big clubs in each division's season
# A club with this many matches of the season shows that the season's first round is played.
ROUND_PLAYED = 2


def big_clubs(tables: Tables, division: str, season: str, top: int) -> set[str]:
    """The big clubs of one division's season.

    Args:
        tables: The tables read from the played matches before the date.
        division: The division code.
        season: The season code.
        top: The number of big clubs.

    Returns:
        The first ``top`` clubs of the season in the table of the season before, by points, then
        goal difference, then goals scored. An empty set before a club of the season has played
        :data:`ROUND_PLAYED` matches, or when the season before isn't in the data.
    """
    now = tables.rows.get((division, season), {})
    # pragma: no mutate, equivalent: a default of 0 or 1 is under ROUND_PLAYED, so both return early
    if max((row[3] for row in now.values()), default=0) < ROUND_PLAYED:  # pragma: no mutate
        return set()
    last = tables.rows.get((division, previous(season)), {})
    stayed = [team for team in last if team in now]
    stayed.sort(key=lambda team: last[team][:3], reverse=True)
    return set(stayed[:top])


def forecast(match: betting.Match, big: set[str], min_prob: float) -> betting.Forecast | None:
    """The forecast and the bet on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        big: The big clubs of the fixture's division and season.
        min_prob: The fair probability above which a big club is backed.

    Returns:
        The forecast with its bet, or None when no bookmaker has all three prices.
    """
    # The bound of 0 is under every price, so the mean-odds forecast comes with no bet.
    # pragma: no mutate, equivalent: decimal odds are above 1, so 0 and 1 act the same
    base = best_price.forecast(match, 0.0)  # pragma: no mutate
    pinnacle = match.three_way(REFERENCE, football.PRE)
    fair = fair_probs(match)
    # fair_probs is None exactly when Pinnacle's quote is None; the second test is for the types.
    # pragma: no mutate, equivalent: the two tests are true together, so "or" and "and" act the same
    if pinnacle is None or fair is None:  # pragma: no mutate
        return base
    bets = []
    if match.played < PINNACLE_STALE_FROM:
        sides = (match.home, match.away)
        # pragma: no mutate, equivalent: both tuples have two items, so strict changes nothing
        for outcome, team in zip(best_price.TEAMS, sides, strict=True):  # pragma: no mutate
            if team in big and fair[outcome] > min_prob:
                bets.append(betting.Bet(outcome, 1.0, REFERENCE, pinnacle[outcome]))
    return betting.Forecast(match.key, fair, tuple(bets))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Tables | None = None,
) -> tuple[list[betting.Forecast], Tables]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: ``min_prob`` and ``top``.
        state: The :class:`Tables` of the last call, or None on the first.

    Returns:
        ``(forecasts, tables)``.
    """
    tables = state if state is not None else Tables()
    tables.read(history)
    min_prob = float(params.get("min_prob", DEFAULT_MIN_PROB))
    top = int(params.get("top", DEFAULT_TOP))
    forecasts = []
    for m in upcoming:
        big = big_clubs(tables, m.division, m.season, top)
        if (fc := forecast(m, big, min_prob)) is not None:
            forecasts.append(fc)
    return forecasts, tables
