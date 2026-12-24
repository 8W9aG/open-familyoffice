"""Back the outcome that a division's odds have underrated over a trailing window.

The rule keeps one ratio for each division and each outcome (home, draw, away). It reads the
matches of the last ``window_days`` days. The ratio is the number of times that the outcome came,
divided by the sum of its margin-free probabilities ``q``. ``S`` is the booksum, the sum of
``1 / best odds`` over the three outcomes, and ``q`` is ``1 / best odds / S``. The ratios are
measured again every ``refit_days`` days. An outcome is bet when its ratio is above the match's
``S``. That is the same as ``ratio * q * odds > 1``.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    best_three,
)

Triple = tuple[float, float, float]


def margin_free(best: Sequence[tuple[str, float]]) -> tuple[Triple, float]:
    """The three probabilities of the best prices with their margin removed, and the booksum.

    Args:
        best: ``(book, odds)`` for the home team, the draw and the away team.

    Returns:
        ``(q, booksum)``: ``q`` sums to 1 over the three outcomes.
    """
    home, draw, away = (1.0 / odds for _, odds in best)
    booksum = home + draw + away
    return (home / booksum, draw / booksum, away / booksum), booksum


@dataclass
class Division:
    """The priced matches and the current ratios of one division.

    Attributes:
        matches: ``(date, q, outcome)`` of each completed match with prices, oldest first.
        ratios: The ratio of each outcome at the last fit, or None when it had too few matches.
        last_fit: The date of the last fit, or None before the first one.
    """

    matches: deque[tuple[date, Triple, int]] = field(default_factory=deque)
    ratios: Triple | None = None
    last_fit: date | None = None

    def refit(self, today: date, params: Mapping[str, Any]) -> Triple | None:
        """Measure the ratios again when they are ``refit_days`` old or more, and return them.

        A window with too few matches gives no ratios and is measured again on the next date.

        Args:
            today: The date of the fixtures to forecast.
            params: ``window_days``, ``refit_days`` and ``min_matches``.

        Returns:
            The ratio of each outcome, or None when the window has too few matches.
        """
        if self.last_fit and (today - self.last_fit).days < int(params["refit_days"]):
            return self.ratios
        first = today - timedelta(days=int(params["window_days"]))
        while self.matches and self.matches[0][0] < first:
            self.matches.popleft()
        if len(self.matches) < int(params["min_matches"]):
            self.ratios = self.last_fit = None
            return None
        home, draw, away = (
            sum(outcome == o for _, _, outcome in self.matches)
            / sum(q[o] for _, q, _ in self.matches)
            for o in range(3)
        )
        self.ratios, self.last_fit = (home, draw, away), today
        return self.ratios


@dataclass
class State:
    """The divisions read so far, and how many matches of the history were read.

    Attributes:
        divisions: The :class:`Division` of each division code.
        seen: The number of matches of the history already read.
    """

    divisions: dict[str, Division] = field(default_factory=dict)
    seen: int = 0

    def read(self, history: Sequence[betting.Match]) -> None:
        """Add the completed matches of ``history`` that were not read before.

        Args:
            history: The matches before the date, in order. Each call extends the last one.
        """
        for m in history[self.seen :]:
            best = best_three(m)
            if m.outcome is None or best is None:
                continue
            division = self.divisions.setdefault(m.division, Division())
            division.matches.append((m.played, margin_free(best)[0], m.outcome))
        self.seen = len(history)


def forecast(match: betting.Match, ratios: Triple) -> betting.Forecast | None:
    """The forecast and the bets on one blind fixture.

    Args:
        match: The fixture, with only its pre-match odds.
        ratios: The ratio of each outcome in the fixture's division.

    Returns:
        The forecast with its bets, or None when no bookmaker has all three prices.
    """
    best = best_three(match)
    if best is None:
        return None
    q, booksum = margin_free(best)
    home, draw, away = (ratios[o] * q[o] for o in range(3))
    total = home + draw + away
    bets = tuple(
        betting.Bet(o, 1.0, book, odds)
        for o, (book, odds) in enumerate(best)
        if ratios[o] > booksum
    )
    return betting.Forecast(match.key, (home / total, draw / total, away / total), bets)


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: State | None = None,
) -> tuple[list[betting.Forecast], State]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures.
        params: ``window_days``, ``refit_days`` and ``min_matches``.
        state: The :class:`State` of the last call, or None on the first.

    Returns:
        ``(forecasts, state)``.
    """
    state = state if state is not None else State()
    state.read(history)
    forecasts = []
    for m in upcoming:
        division = state.divisions.get(m.division)
        ratios = division.refit(m.played, params) if division else None
        if ratios is not None and (fc := forecast(m, ratios)) is not None:
            forecasts.append(fc)
    return forecasts, state
