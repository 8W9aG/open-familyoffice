"""Shared x-axis time ticks and span alt-text prefix for tearsheet charts (#1349).

Both tearsheet charts plot against the period index (``0..len(returns)``).
Trading periods leave no weekend or holiday gaps.
This module draws vertical hairlines and date labels at the start of chosen years or months.
Labels thin automatically so they never collide on wide or phone screens.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import datetime
from typing import TypeVar

from labinacan.figures.svg import Panel

SHORT_SPAN_DAYS = 730.0  # spans under two years show months instead of years
YEAR_STEPS = (1, 2, 5, 10)
MONTH_STEPS = (1, 2, 3, 6)
MAX_YEAR_LABELS = 12
MAX_MONTH_LABELS = 8
MIN_YEAR_GAP_PX = 48.0  # ~26 px for "2026" plus ~22 px breathing room
MIN_MONTH_GAP_PX = 76.0  # ~50 px for "Jan 2026" plus ~26 px breathing room
PANEL_WIDTH = 660.0  # the tearsheet panel's width, in SVG pixels
LABEL_OFFSET = 15  # pixels below the panel, matching labinacan's Panel.grid_x
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

T = TypeVar("T")


def _thin(
    keys: Sequence[T],
    steps: Sequence[int],
    limit: int,
    match: Callable[[T, int], bool],
) -> list[T]:
    """Keep calendar-aligned keys using the smallest step in ``steps`` within ``limit``.

    Args:
        keys: Ordered calendar keys present in the series.
        steps: Candidate step sizes in ascending order.
        limit: Maximum number of labels to keep before trying a larger step.
        match: Predicate returning True when a key aligns with a given step.

    Returns:
        The thinned list of calendar keys.
    """
    for step in steps[:-1]:
        chosen = [k for k in keys if match(k, step)]
        if len(chosen) <= limit:
            return chosen
    return [k for k in keys if match(k, steps[-1])]


def _drop_crowded(ticks: list[tuple[int, str]], min_dx: float) -> list[tuple[int, str]]:
    """Drop ticks closer than ``min_dx``, preferring calendar boundaries over a partial start.

    Args:
        ticks: Candidate ``(x_index, label)`` pairs in ascending order.
        min_dx: Minimum spacing between adjacent tick indices.

    Returns:
        Filtered ticks separated by at least ``min_dx``.
    """
    if len(ticks) >= 2 and ticks[0][0] == 1 and ticks[1][0] - ticks[0][0] < min_dx:
        ticks = ticks[1:]
    kept: list[tuple[int, str]] = []
    for x, label in ticks:
        if not kept or x - kept[-1][0] >= min_dx:
            kept.append((x, label))
    return kept


def time_ticks(times: Sequence[str], panel_width: float = PANEL_WIDTH) -> list[tuple[int, str]]:
    """Choose ``(x_index, label)`` ticks for a chart whose periods end at ``times``.

    Period ``i`` sits at ``x = i + 1`` on ``_wealth``'s ``0..len(returns)`` axis.

    Args:
        times: Each period's end time, as ISO 8601, in time order.
        panel_width: The panel's width in SVG pixels, for collision spacing.

    Returns:
        Sorted ``(x_index, label)`` pairs, empty when ``times`` is empty.
    """
    if not times:
        return []
    parsed = [datetime.fromisoformat(t) for t in times]
    span_days = (parsed[-1] - parsed[0]).total_seconds() / 86400
    if span_days < SHORT_SPAN_DAYS:
        # Spans under two years label months so short records still read cleanly.
        months: dict[tuple[int, int], int] = {}
        for i, t in enumerate(parsed):
            months.setdefault((t.year, t.month), i + 1)
        picked_m = _thin(
            list(months), MONTH_STEPS, MAX_MONTH_LABELS, lambda k, s: (k[1] - 1) % s == 0
        )
        ticks = [(months[k], f"{MONTHS[k[1] - 1]} {k[0]}") for k in picked_m]
        min_gap = MIN_MONTH_GAP_PX
    else:
        by_year: dict[int, int] = {}
        for i, t in enumerate(parsed):
            by_year.setdefault(t.year, i + 1)
        picked_y = _thin(list(by_year), YEAR_STEPS, MAX_YEAR_LABELS, lambda y, s: y % s == 0)
        ticks = [(by_year[y], str(y)) for y in picked_y]
        min_gap = MIN_YEAR_GAP_PX
    return _drop_crowded(ticks, min_gap / panel_width * len(times))


def draw_time_axis(panel: Panel, times: Sequence[str]) -> None:
    """Draw vertical grid hairlines and date labels under ``panel`` for ``times``.

    Args:
        panel: The chart panel, whose ``x_range`` is ``(0, len(times))``.
        times: Each period's end time, as ISO 8601, or empty for no x-axis ticks.
    """
    for x_index, label in time_ticks(times, panel.width):
        px = panel.x(x_index)
        panel.figure.line(px, panel.top, px, panel.top + panel.height, "grid")
        panel.figure.text(px, panel.top + panel.height + LABEL_OFFSET, label, "small", "middle")


def span_prefix(times: Sequence[str]) -> str:
    """Return the alt text's span prefix, or empty when ``times`` is empty.

    Args:
        times: Each period's end time, as ISO 8601.

    Returns:
        ``"From YYYY to YYYY: "`` across years, ``"In YYYY: "`` within one year, or ``""``.
    """
    if not times:
        return ""
    first = datetime.fromisoformat(times[0]).year
    last = datetime.fromisoformat(times[-1]).year
    return f"In {first}: " if first == last else f"From {first} to {last}: "
