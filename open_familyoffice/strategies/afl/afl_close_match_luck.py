"""Back each month the AFL team that lost more of its close matches.

A close match is one that a team won by 1 to ``close_max`` points. A team's record is its close
wins less its close losses, over the ``window`` calendar months before a month. A team with fewer
than ``min_matches`` matches in those months, close or not, has no record.

The records are made on the first match date of each calendar month, from the matches of earlier
months. They hold for the whole month. The rule bets when the two teams of a match have records
at least ``min_gap`` apart. It bets one unit on the team with the lower record, at the opening
price. The forecast for the scoring checks is the opening prices, as probabilities scaled to sum
to 1.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.afl.afl_short_break_fade import forecast
from open_familyoffice.strategies.tennis.atp_odds_momentum import month


@dataclass
class Records:
    """The month's record of each team.

    Attributes:
        month: The month of the records, as :func:`month` numbers it, or None before the first.
        net: Each team's close wins less its close losses, by team name.
    """

    month: int | None = None
    net: dict[str, int] = field(default_factory=dict)


def records(
    history: Sequence[betting.Match], now: int, window: int, close_max: int, least: int
) -> dict[str, int]:
    """Each team's close wins less its close losses, over the months before one month.

    Args:
        history: The matches before a date, in order.
        now: The month, as :func:`month` numbers it.
        window: The number of calendar months before ``now`` that count.
        close_max: The largest margin of a close match, in points.
        least: The least number of a team's matches in those months.

    Returns:
        The record by team name. A team with fewer than ``least`` matches is not in it.
    """
    played: Counter[str] = Counter()
    net: Counter[str] = Counter()
    for m in history:
        if (m.home_goals is None or m.away_goals is None
                or not now - window <= month(m.played) < now):  # fmt: skip
            continue
        played.update((m.home, m.away))
        margin = m.home_goals - m.away_goals
        if 0 < margin <= close_max:
            net[m.home] += 1
            net[m.away] -= 1
        elif 0 < -margin <= close_max:
            net[m.home] -= 1
            net[m.away] += 1
    return {team: net[team] for team, n in played.items() if n >= least}


def side(match: betting.Match, net: Mapping[str, int], min_gap: int) -> int | None:
    """The side with the lower record, when the two records are far enough apart.

    Args:
        match: The fixture.
        net: Each team's record for the month.
        min_gap: The least gap between the two records for a bet, at least 1.

    Returns:
        ``HOME`` or ``AWAY``, or None when a team has no record or the gap is smaller.
    """
    if match.home not in net or match.away not in net:
        return None
    gap = net[match.home] - net[match.away]
    if gap >= min_gap:
        return AWAY
    return HOME if gap <= -min_gap else None


def step(
    history: Sequence[betting.Match],
    upcoming: Sequence[betting.Match],
    params: Mapping[str, Any],
    state: Records | None = None,
) -> tuple[list[betting.Forecast], Records]:
    """The forecasts and bets for one match date.

    Args:
        history: The matches before the date, in order.
        upcoming: The date's blind fixtures. They share one date.
        params: The strategy's parameters: ``window``, ``close_max``, ``min_matches`` and
            ``min_gap``.
        state: The month's records from the last call, or None on the first.

    Returns:
        ``(forecasts, records)``: a forecast for each fixture with prices.
    """
    kept = state if state is not None else Records()
    if not upcoming:
        return [], kept
    if (now := month(upcoming[0].played)) != kept.month:
        limits = (int(params["window"]), int(params["close_max"]), int(params["min_matches"]))
        kept = Records(now, records(history, now, *limits))
    found = [forecast(m, side(m, kept.net, int(params["min_gap"]))) for m in upcoming]
    return [fc for fc in found if fc is not None], kept
