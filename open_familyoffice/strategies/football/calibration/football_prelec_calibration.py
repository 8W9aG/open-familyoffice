"""Causal quarterly Prelec probability-weighting calibration for football odds.

Implements Snowberg and Wolfers's (2010) Prelec probability-weighting inversion
(``docs/literature/favourite-longshot-bias.md``) on three-way football odds. For each
fixture, the rule takes the best pre-closing price across eligible individual bookmakers
(:data:`BOOKS`, without Pinnacle from :data:`PINNACLE_STALE_FROM`). Those prices give
the booksum and normalized probabilities ``q = (q_H, q_D, q_A)``. Matches with booksum
below 1.0 are skipped from fitting and betting so stale-quote arbitrage triggers no bet.

Each division fits its own exponent ``a`` in ``[min_a, max_a]`` once ``min_matches``
completed prior matches exist. Golden-section search minimizes three-way log loss under
``p_tilde_k = exp(-(-ln q_k) ** (1 / a))``, refitting every ``refit_days`` calendar days.
After warmup, each match with booksum at least 1.0 checks ``p_hat_k * best_odds_k - 1``.
The rule bets one unit on the single outcome with the largest positive expected return.
The bet takes that outcome's best eligible individual bookmaker pre-closing price.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

import numpy as np
from numpy.typing import NDArray

from open_familyoffice import betting, football
from open_familyoffice.strategies.football_favourites_best_price import BOOKS
from open_familyoffice.strategies.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
    SOFT_BOOKS,
)

DEFAULT_MIN_MATCHES = 500
DEFAULT_REFIT_DAYS = 90
DEFAULT_MIN_A = 0.5
DEFAULT_MAX_A = 1.5
PHI = (math.sqrt(5.0) - 1.0) / 2.0  # golden ratio conjugate for 1D search
SEARCH_STEPS = 40  # interval shrinks by PHI**40 < 5e-9 on [0.5, 1.5]

Triple = tuple[float, float, float]
BestQuotes = tuple[tuple[str, float], tuple[str, float], tuple[str, float]]
Obs = tuple[float, float, float, int]


def eligible_books(played: date) -> tuple[str, ...]:
    """Individual bookmakers eligible on ``played``.

    Args:
        played: Match calendar date.

    Returns:
        :data:`SOFT_BOOKS` on or after :data:`PINNACLE_STALE_FROM`, else :data:`BOOKS`.
    """
    return SOFT_BOOKS if played >= PINNACLE_STALE_FROM else BOOKS


def best_quotes(match: betting.Match) -> BestQuotes | None:
    """Best pre-closing price and bookmaker per outcome among eligible individual books.

    Args:
        match: Fixture with pre-match odds.

    Returns:
        ``((book_H, odds_H), (book_D, odds_D), (book_A, odds_A))``, or None when no
        eligible individual bookmaker quotes all three outcomes.
    """
    quotes = [
        (book, q)
        for book in eligible_books(match.played)
        if (q := match.three_way(book, football.PRE)) is not None
    ]
    if not quotes:
        return None
    best: list[tuple[str, float]] = []
    for outcome in range(3):
        book, prices = max(quotes, key=lambda bq: bq[1][outcome])
        best.append((book, prices[outcome]))
    return (best[0], best[1], best[2])


def best_probs(best: BestQuotes) -> tuple[Triple, float]:
    """Normalized probabilities and booksum from the best pre-closing quotes.

    Args:
        best: Best ``(bookmaker, decimal_odds)`` pair for Home, Draw, and Away.

    Returns:
        ``((q_H, q_D, q_A), booksum)`` where ``q`` sums to 1.0.
    """
    inv = (1.0 / best[0][1], 1.0 / best[1][1], 1.0 / best[2][1])
    booksum = inv[0] + inv[1] + inv[2]
    return (inv[0] / booksum, inv[1] / booksum, inv[2] / booksum), booksum


def prelec_probs(probs: Triple, exponent: float) -> Triple:
    """Invert Prelec's single-parameter probability weighting on three-way probabilities.

    Args:
        probs: Strictly positive normalized probabilities ``(q_H, q_D, q_A)``.
        exponent: Prelec exponent ``a > 0`` (``a < 1`` lifts favourites, shrinks longshots).

    Returns:
        Normalized Prelec-inverted probabilities ``(p_H, p_D, p_A)``.
    """
    inv_a = 1.0 / exponent
    logits = tuple(-((-math.log(p)) ** inv_a) for p in probs)
    peak = max(logits)
    weights = tuple(math.exp(v - peak) for v in logits)
    total = sum(weights)
    return (weights[0] / total, weights[1] / total, weights[2] / total)


def _mean_log_loss(
    neg_log_q: NDArray[np.float64],
    outcomes: NDArray[np.intp],
    rows: NDArray[np.intp],
    exponent: float,
) -> float:
    """Mean three-way log loss of Prelec-inverted probabilities at ``exponent``."""
    logits = -np.power(neg_log_q, 1.0 / exponent)
    peak = logits.max(axis=1, keepdims=True)
    shifted = logits - peak
    lse = np.log(np.exp(shifted).sum(axis=1))
    return float(np.mean(lse - shifted[rows, outcomes]))


def fit_exponent(
    obs: Sequence[Obs],
    low: float = DEFAULT_MIN_A,
    high: float = DEFAULT_MAX_A,
) -> float:
    """Fit Prelec's exponent ``a`` in ``[low, high]`` by minimizing three-way log loss.

    Args:
        obs: Historical ``(-ln q_H, -ln q_D, -ln q_A, outcome)`` tuples.
        low: Lower bound on ``a``.
        high: Upper bound on ``a``.

    Returns:
        Fitted Prelec exponent ``a_hat`` found by golden-section search.
    """
    neg_log_q = np.array([row[:3] for row in obs])
    outcomes = np.array([row[3] for row in obs])
    rows = np.arange(len(outcomes))
    lo, hi = low, high
    c = hi - PHI * (hi - lo)
    d = lo + PHI * (hi - lo)
    fc = _mean_log_loss(neg_log_q, outcomes, rows, c)
    fd = _mean_log_loss(neg_log_q, outcomes, rows, d)
    for _ in range(SEARCH_STEPS):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - PHI * (hi - lo)
            fc = _mean_log_loss(neg_log_q, outcomes, rows, c)
        else:
            lo, c, fc = c, d, fd
            d = lo + PHI * (hi - lo)
            fd = _mean_log_loss(neg_log_q, outcomes, rows, d)
    return 0.5 * (lo + hi)


@dataclass
class _State:
    """Incremental walk-forward observations and quarterly fits per division."""

    # pragma: no mutate, equivalent: history[None:] reads the same matches as history[0:]
    seen: int = 0  # pragma: no mutate
    obs: dict[str, list[Obs]] = field(default_factory=dict)
    exponents: dict[str, float] = field(default_factory=dict)
    last_fit: dict[str, date] = field(default_factory=dict)

    def read(self, history: Sequence[betting.Match]) -> None:
        """Append newly completed matches with valid quotes and booksum >= 1.0."""
        for match in history[self.seen :]:
            outcome = match.outcome
            if outcome is None:
                continue
            best = best_quotes(match)
            if best is None:
                continue
            probs, booksum = best_probs(best)
            if booksum < 1.0:
                continue
            row = (-math.log(probs[0]), -math.log(probs[1]), -math.log(probs[2]), outcome)
            self.obs.setdefault(match.division, []).append(row)
        self.seen = len(history)

    def exponent_for(
        self,
        division: str,
        today: date,
        min_matches: int,
        refit_days: int,
        low: float,
        high: float,
    ) -> float | None:
        """Return ``division``'s fitted exponent as of ``today``, refitting if due."""
        div_obs = self.obs.get(division)
        if not div_obs or len(div_obs) < min_matches:
            return None
        prev = self.last_fit.get(division)
        if prev is None or (today - prev).days >= refit_days:
            self.exponents[division] = fit_exponent(div_obs, low, high)
            self.last_fit[division] = today
        return self.exponents[division]


def forecast(match: betting.Match, exponent: float | None) -> betting.Forecast | None:
    """Build the Prelec-calibrated forecast and optional unit bet for one fixture.

    Args:
        match: Blind upcoming fixture.
        exponent: Fitted Prelec exponent for ``match.division``, or None during warmup.

    Returns:
        :class:`betting.Forecast` with at most one unit bet, or None when unpriced.
    """
    best = best_quotes(match)
    if best is None:
        return None
    q, booksum = best_probs(best)
    if exponent is None or booksum < 1.0:
        return betting.Forecast(match.key, q)
    probs = prelec_probs(q, exponent)
    evs = [(probs[o] * best[o][1] - 1.0, o) for o in range(3)]
    best_ev, outcome = max(evs)
    if best_ev <= 0.0:
        return betting.Forecast(match.key, probs)
    book, price = best[outcome]
    return betting.Forecast(match.key, probs, (betting.Bet(outcome, 1.0, book, price),))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: _State | None = None,
) -> tuple[list[betting.Forecast], _State]:
    """Causal quarterly Prelec calibration step for one match date.

    Args:
        history: Completed matches strictly before the current match date.
        upcoming: Blind fixtures scheduled on the current match date.
        params: Strategy parameters (``min_matches``, ``refit_days``, ``min_a``, ``max_a``).
        state: Walk-forward state from the previous date, or None on the first call.

    Returns:
        ``(forecasts, state)`` for all priced fixtures on this date.
    """
    cur = state if state is not None else _State()
    cur.read(history)
    min_matches = int(params.get("min_matches", DEFAULT_MIN_MATCHES))
    refit_days = int(params.get("refit_days", DEFAULT_REFIT_DAYS))
    low = float(params.get("min_a", DEFAULT_MIN_A))
    high = float(params.get("max_a", DEFAULT_MAX_A))
    forecasts: list[betting.Forecast] = []
    for match in upcoming:
        exponent = cur.exponent_for(
            match.division, match.played, min_matches, refit_days, low, high
        )
        fc = forecast(match, exponent)
        if fc is not None:
            forecasts.append(fc)
    return forecasts, cur
