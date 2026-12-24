"""Back teams whose recent points ran below their odds (Wheatcroft, 2020).

The Combined Odds Distribution (COD) statistic of a team is a quantile. Take the team's actual
points over its last ``window`` league matches of the season. The odds of those matches, best
prices normalised, imply a distribution of points. COD is the quantile of the actual points in
it. A tie with the actual total counts half.
A unit bet is placed on the home or the away team when its COD is below ``alpha``. The bet is at
the best price among the individual bookmakers. Draws aren't bet. The forecast for the scoring
checks is the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing.football_favourites_best_price import BOOKS

WINDOW = 5  # league matches in the look-back, about one month of fixtures
ALPHA = 0.125  # the paper's smallest COD cutoff
POINTS = (3, 1, 0)  # points for a win, a draw and a defeat

Probs = tuple[float, float, float]  # a team's chances of a win, a draw and a defeat
# One past match of a team: its points, and its chances from the best prices (None without them).
Played = tuple[int, Probs | None]
Log = dict[tuple[str, str, str], list[Played]]  # (division, season, team) -> its matches in order


def best_prices(match: betting.Match) -> tuple[float, float, float] | None:
    """The highest pre-match odds on each outcome among the individual bookmakers.

    Args:
        match: The match.

    Returns:
        ``(home, draw, away)`` best odds, or None when no bookmaker has all three prices.
    """
    quotes = [q for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    return max(q[0] for q in quotes), max(q[1] for q in quotes), max(q[2] for q in quotes)


def cod(played: Sequence[Played], window: int) -> float | None:
    """The COD statistic over a team's last ``window`` matches.

    The distribution of the points total is exact, by convolution of the matches' outcomes.

    Args:
        played: The team's matches of the season, oldest first.
        window: The number of last matches to read.

    Returns:
        ``P(total < actual) + 0.5 * P(total = actual)``, or None when the team has fewer than
        ``window`` matches or one of the last ``window`` has no prices.
    """
    if len(played) < window:
        return None
    last = played[len(played) - window :]
    dist = {0: 1.0}
    for _, probs in last:
        if probs is None:
            return None
        step: dict[int, float] = {}
        for total, mass in dist.items():
            # pragma: no mutate, equivalent: POINTS and probs both have 3 items
            for pts, p in zip(POINTS, probs, strict=True):  # pragma: no mutate
                step[total + pts] = step.get(total + pts, 0.0) + mass * p
        dist = step
    actual = sum(pts for pts, _ in last)
    below = sum(mass for total, mass in dist.items() if total < actual)
    return below + 0.5 * dist[actual]  # every total is a key, with mass 0 when impossible


def record(log: Log, match: betting.Match) -> None:
    """Add a played match to both teams' logs.

    Args:
        log: The teams' logs, changed in place.
        match: A match with its result.
    """
    outcome = match.outcome
    if outcome is None:
        return
    best = best_prices(match)
    home: Probs | None = None
    away: Probs | None = None
    if best is not None:
        # pragma: no mutate, equivalent: a common factor on the implied cancels in the scaling
        implied = [1.0 / o for o in best]  # pragma: no mutate
        total = sum(implied)
        h, d, a = (x / total for x in implied)
        home, away = (h, d, a), (a, d, h)
    log.setdefault((match.division, match.season, match.home), []).append((POINTS[outcome], home))
    log.setdefault((match.division, match.season, match.away), []).append(
        (POINTS[2 - outcome], away)
    )


def forecast(match: betting.Match, log: Log, window: int, alpha: float) -> betting.Forecast | None:
    """The mean-odds forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        log: The teams' logs of played matches.
        window: The number of last matches in the COD statistic.
        alpha: A team is backed when its COD statistic is below this.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    quotes = [(book, q) for book in BOOKS if (q := match.three_way(book, football.PRE))]
    if not quotes:
        return None
    # pragma: no mutate, equivalent: a common factor on the means cancels in the scaling
    mean = [statistics.fmean(1.0 / q[o] for _, q in quotes) for o in range(3)]  # pragma: no mutate
    total = sum(mean)
    probs = (mean[0] / total, mean[1] / total, mean[2] / total)
    bets = []
    for outcome, team in ((0, match.home), (2, match.away)):
        stat = cod(log.get((match.division, match.season, team), []), window)
        if stat is not None and stat < alpha:
            book, prices = max(quotes, key=lambda bq: bq[1][outcome])
            bets.append(betting.Bet(outcome, 1.0, book, prices[outcome]))
    return betting.Forecast(match.key, probs, tuple(bets))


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
        record(log, match)
    window = int(params.get("window", WINDOW))
    alpha = float(params.get("alpha", ALPHA))
    forecasts = [fc for m in upcoming if (fc := forecast(m, log, window, alpha)) is not None]
    return forecasts, (len(history), log)
