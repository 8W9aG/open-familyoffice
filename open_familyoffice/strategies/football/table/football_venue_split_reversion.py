"""Fade extreme home-away goal-difference splits updated each quarter.

On the first match date of each calendar quarter, the rule reads each division's completed matches
over the trailing ``window`` days. A team qualifies when it has at least ``min_venue_matches``
home matches and ``min_venue_matches`` away matches. For each qualifying team, the rule computes
``0.5 * (gd_home - gd_away) - hfa``, where ``hfa`` is the division's mean home goal difference.
That table stays fixed for the whole quarter. When both teams qualify, the rule sums their excess
splits. It bets one unit on the away team when that sum is at least ``min_gap``. It bets one unit
on the home team when that sum is at most ``-min_gap``. Each bet uses the best pre-match price
among individual bookmakers. The forecast is the mean inverse odds across those bookmakers,
through :func:`football_heavy_defeat_rebound.priced`.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_heavy_defeat_rebound import priced
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)
from open_familyoffice.strategies.tennis.atp_retirement_quarter_fade import quarter


@dataclass(frozen=True)
class Table:
    """The quarter's venue-split table.

    Attributes:
        quarter: The calendar quarter number from :func:`quarter`, or None before the first call.
        excess: Mapping from ``(division, team)`` to its excess home-minus-away goal difference.
    """

    quarter: int | None = None
    excess: Mapping[tuple[str, str], float] = field(default_factory=dict)


def splits(
    history: Sequence[betting.Match],
    cutoff: date,
    min_venue: int,
) -> dict[tuple[str, str], float]:
    """Compute each qualifying team's excess home-away goal-difference split per division.

    Args:
        history: Completed matches before the match date, in chronological order.
        cutoff: Earliest match date included in the trailing window.
        min_venue: Minimum home matches and minimum away matches required for a team.

    Returns:
        Mapping from ``(division, team)`` to ``0.5 * (gd_home - gd_away) - hfa``.
    """
    div_sum: dict[str, int] = defaultdict(int)
    div_cnt: dict[str, int] = defaultdict(int)
    home_sum: dict[tuple[str, str], int] = defaultdict(int)
    home_cnt: dict[tuple[str, str], int] = defaultdict(int)
    away_sum: dict[tuple[str, str], int] = defaultdict(int)
    away_cnt: dict[tuple[str, str], int] = defaultdict(int)

    for m in reversed(history):
        if m.played < cutoff:
            # pragma: no mutate, equivalent: history is sorted by date
            break  # pragma: no mutate
        if m.home_goals is None or m.away_goals is None:
            continue
        diff = m.home_goals - m.away_goals
        div_sum[m.division] += diff
        div_cnt[m.division] += 1
        home_key = (m.division, m.home)
        away_key = (m.division, m.away)
        home_sum[home_key] += diff
        home_cnt[home_key] += 1
        away_sum[away_key] -= diff
        away_cnt[away_key] += 1

    out: dict[tuple[str, str], float] = {}
    for key, h_count in home_cnt.items():
        a_count = away_cnt.get(key, 0)
        if h_count < min_venue or a_count < min_venue:
            continue
        division = key[0]
        hfa = div_sum[division] / div_cnt[division]
        gd_home = home_sum[key] / h_count
        gd_away = away_sum[key] / a_count
        out[key] = 0.5 * (gd_home - gd_away) - hfa
    return out


def side(
    match: betting.Match,
    excess: Mapping[tuple[str, str], float],
    min_gap: float,
) -> int | None:
    """Select the outcome to back in ``match``, or None for no bet.

    Args:
        match: The blind fixture.
        excess: The quarter's excess venue-split table.
        min_gap: Minimum combined excess split in goals per match required to bet.

    Returns:
        ``AWAY`` when ``excess(home) + excess(away) >= min_gap``, ``HOME`` when
        ``excess(home) + excess(away) <= -min_gap``, or None otherwise.
    """
    home_ex = excess.get((match.division, match.home))
    away_ex = excess.get((match.division, match.away))
    if home_ex is None or away_ex is None:
        return None
    gap = home_ex + away_ex
    if gap >= min_gap:
        return AWAY
    if gap <= -min_gap:
        return HOME
    return None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Table | None = None,
) -> tuple[list[betting.Forecast], Table]:
    """Build forecasts and bets for one match date.

    Args:
        history: Matches before the date, in chronological order.
        upcoming: Blind fixtures sharing one match date.
        params: Strategy parameters: ``window``, ``min_venue_matches``, and ``min_gap``.
        state: The :class:`Table` from the prior call, or None on the first call.

    Returns:
        ``(forecasts, table)``: one forecast per priced fixture, and the active quarter's table.
    """
    table = state if state is not None else Table()
    if not upcoming:
        return [], table
    first = upcoming[0].played
    if (now := quarter(first)) != table.quarter:
        cutoff = first - timedelta(days=int(params["window"]))
        table = Table(now, splits(history, cutoff, int(params["min_venue_matches"])))
    min_gap = float(params["min_gap"])
    found = [priced(m, side(m, table.excess, min_gap)) for m in upcoming]
    return [fc for fc in found if fc is not None], table
