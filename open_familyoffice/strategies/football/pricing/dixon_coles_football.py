"""Dixon–Coles (1997) football betting strategy across the English divisions (#742).

Fits :mod:`open_familyoffice.betting.dixon_coles` causally before each match date across pooled
divisions so promotion and relegation link team strengths. Backs any outcome whose model
probability over implied pre-match probability exceeds ``threshold`` (``p_model * o_pre > r``).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any

from open_familyoffice.betting import betting, dixon_coles
from open_familyoffice.data.markets import football

MIN_HALF_WEEKS = 60.0  # Dixon & Coles §4.3: minimum history span before betting
DEFAULT_THRESHOLD = 1.10  # r > 1 ratio of model probability to implied probability
MAX_KELLY_UNITS = 5.0  # cap on fractional Kelly units per bet


@dataclass(frozen=True)
class _State:
    """Walk-forward state carrying the latest fitted model and result cache."""

    model: dixon_coles.Model | None
    results: tuple[dixon_coles.Result, ...]
    seen: int
    last_fit: date | None


def _book_odds(
    match: betting.Match, preferred: str
) -> tuple[str, tuple[float, float, float]] | None:
    """Pick the pre-match 3-way odds for ``preferred`` or the first fallback book.

    Args:
        match: Blind pre-match fixture.
        preferred: Preferred bookmaker code.

    Returns:
        ``(bookmaker, (o_home, o_draw, o_away))``, or None if unavailable.
    """
    for book in (preferred, *(b for b in betting.PRE_BOOKS if b != preferred)):
        prices = match.three_way(book, football.PRE)
        if prices is not None:
            return book, prices
    return None


def _stake(prob: float, price: float, sizing: str, kelly_fraction: float) -> float:
    """Compute bet stake in units for ``sizing`` (``"unit"`` or ``"kelly"``).

    Args:
        prob: Model probability of the outcome.
        price: Pre-match decimal odds.
        sizing: ``"unit"`` or ``"kelly"``.
        kelly_fraction: Fractional Kelly multiplier.

    Returns:
        Stake size in units.

    Raises:
        ValueError: ``sizing`` is neither ``"unit"`` nor ``"kelly"``.
    """
    if sizing == "unit":
        return 1.0
    if sizing == "kelly":
        edge = (prob * price - 1.0) / (price - 1.0)
        return min(max(edge * kelly_fraction, 0.0), MAX_KELLY_UNITS)
    raise ValueError(f"sizing {sizing!r}: expected 'unit' or 'kelly'")


def _match_forecast(
    model: dixon_coles.Model,
    match: betting.Match,
    preferred: str,
    threshold: float,
    sizing: str,
    kelly_fraction: float,
) -> betting.Forecast | None:
    """Build one match's Dixon–Coles probability forecast and pre-match bets.

    Args:
        model: Fitted Dixon–Coles model.
        match: Blind pre-match fixture.
        preferred: Preferred bookmaker code.
        threshold: Ratio threshold r > 1 from Dixon & Coles §5.
        sizing: ``"unit"`` or ``"kelly"``.
        kelly_fraction: Fractional Kelly multiplier.

    Returns:
        The match :class:`betting.Forecast`, or None if teams or pre-match odds are missing.
    """
    chosen = _book_odds(match, preferred)
    if chosen is None:
        return None
    probs = dixon_coles.predict(model, match.home, match.away)
    if probs is None:
        return None
    book, prices = chosen
    bets: list[betting.Bet] = []
    for idx in range(3):
        # Dixon & Coles §5: bet when p_model / (1 / o_pre) = p_model * o_pre > r.
        if probs[idx] * prices[idx] > threshold:
            size = _stake(probs[idx], prices[idx], sizing, kelly_fraction)
            if size > 0:
                bets.append(betting.Bet(idx, size, book, prices[idx]))
    return betting.Forecast(match.key, probs, tuple(bets))


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[betting.Forecast], _State]:
    """Produce causal Dixon–Coles forecasts and pre-match bets for ``upcoming`` matches.

    Args:
        history: Completed matches strictly before ``upcoming[0].played``.
        upcoming: Blind pre-match fixtures for the current date (no goals or closing odds).
        params: Strategy parameters (``xi``, ``threshold``, ``bookmaker``, ``sizing``,
            ``kelly_fraction``, ``min_half_weeks``, ``refit_days``).
        state: Previous :class:`_State` from the prior match date, or None.

    Returns:
        ``(forecasts, next_state)``.
    """
    prev = state if isinstance(state, _State) else _State(None, (), 0, None)
    if not upcoming or not history:
        return [], prev
    today = upcoming[0].played
    # Extend cached Result objects incrementally so walk-forward avoids rebuilding history.
    new_results = tuple(
        dixon_coles.Result(m.played, m.home, m.away, m.home_goals, m.away_goals)
        for m in history[prev.seen :]
        if m.home_goals is not None and m.away_goals is not None
    )
    results, seen = prev.results + new_results, len(history)
    min_hw = float(params.get("min_half_weeks", MIN_HALF_WEEKS))
    preferred = str(params.get("bookmaker", "Avg"))
    # Skip fitting on dates before pre-match odds exist or before min_half_weeks of history.
    has_odds = any(_book_odds(m, preferred) is not None for m in upcoming)
    span_hw = (today - results[0].played).days / dixon_coles.HALF_WEEK if results else 0.0
    if not has_odds or span_hw < min_hw:
        return [], _State(prev.model, results, seen, prev.last_fit)
    xi = float(params.get("xi", dixon_coles.DEFAULT_XI))
    refit_days = int(params.get("refit_days", 0))
    if prev.model is None or prev.last_fit is None or (today - prev.last_fit).days >= refit_days:
        model, last_fit = dixon_coles.fit(results, today, xi=xi, initial=prev.model), today
    else:
        model, last_fit = prev.model, prev.last_fit
    threshold = float(params.get("threshold", DEFAULT_THRESHOLD))
    sizing, kelly = str(params.get("sizing", "unit")), float(params.get("kelly_fraction", 0.25))
    forecasts = [
        fc
        for m in upcoming
        if (fc := _match_forecast(model, m, preferred, threshold, sizing, kelly)) is not None
    ]
    return forecasts, _State(model, results, seen, last_fit)
