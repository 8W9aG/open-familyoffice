"""Each trade of a unit on its equity chart: a band, an entry dot and an exit ring (#2757).

A trade is one spell in the market (``harness.spells``). It starts in a period that holds a
position after a flat one. It ends in the last period before the unit is flat again. The
equity chart plots against the period index, so period ``i`` spans ``x = i`` to ``x = i + 1``.
A trade over periods ``first`` to ``last`` then moves the growth of 1 from ``ours[first]`` to
``ours[last + 1]``.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from labinacan.figures.svg import Panel

from open_familyoffice.charts import thin

MARKED = 60  # the most trades whose entry and exit the chart marks on the line
SHADE = 0.18  # the strength of a trade's band behind the lines
GAINED, LOST = "fc3", "fc2"  # the fill of a trade's band: green for a gain, orange for a loss
LEGEND = ((GAINED, "Trade gained"), (LOST, "Trade lost"))  # the legend's entries for the bands

Trades = Sequence[tuple[int, int]]  # each trade's first and last period


def shown(trades: Trades, periods: int) -> tuple[tuple[int, int], ...]:
    """The trades that the chart draws: none when one spell covers every period.

    Args:
        trades: Each trade's first and last period.
        periods: The number of the chart's periods.

    Returns:
        The trades, or none for a unit that always holds a position.

    Examples:
        >>> shown([(1, 2)], 4), shown([(0, 3)], 4)
        (((1, 2),), ())
    """
    return () if list(trades) == [(0, periods - 1)] else tuple(trades)


def _gained(trade: tuple[int, int], ours: Sequence[float]) -> bool:
    """True when the trade ended at or above the growth of 1 that it started at.

    Args:
        trade: The trade's first and last period.
        ours: The unit's growth of 1, one more value than its periods.

    Returns:
        Whether the trade gained or broke even.
    """
    first, last = trade
    return ours[last + 1] >= ours[first]


def alt(trades: Trades, ours: Sequence[float]) -> str:
    """The alt text's sentences on the trades, each with a space first, or empty for none.

    Args:
        trades: Each trade's first and last period.
        ours: The unit's growth of 1, one more value than its periods.

    Returns:
        That the unit always holds a position, or how many trades gained and lost.
    """
    if not trades:
        return ""
    if not shown(trades, len(ours) - 1):
        return " It holds a position in every period."
    gained = sum(_gained(t, ours) for t in trades)
    said = (f" It made {len(trades)} trade(s): {gained} gained, shaded green, and "
            f"{len(trades) - gained} lost, shaded orange.")  # fmt: skip
    if len(trades) > MARKED:
        said += f" With more than {MARKED} trades, it marks no entry or exit on the line."
    return said


def draw(panel: Panel, trades: Trades, ours: Sequence[float]) -> None:
    """Shade each trade over the panel's height: green when it gained, orange when it lost.

    Draw them before the lines, so that the lines are on top. With more trades than the panel
    has pixels across, the trades that start in one pixel share a band (:func:`thin.bands`).

    Args:
        panel: The equity chart's panel.
        trades: The trades to draw (:func:`shown`).
        ours: The unit's growth of 1, one more value than its periods.
    """
    top, bottom = panel.top, panel.top + panel.height
    marked = [(first, last, _gained((first, last), ours)) for first, last in trades]
    for first, last, gained in thin.bands(marked, len(ours) - 1, round(panel.width)):
        x0, x1 = panel.x(first), panel.x(last + 1)
        fill = GAINED if gained else LOST
        panel.figure.shaded([(x0, top), (x1, top), (x1, bottom), (x0, bottom)], fill, SHADE)


def mark(panel: Panel, trades: Trades, ours: Sequence[float]) -> None:
    """Mark each trade's entry with a dot and its exit with a ring, on the unit's line.

    A trade still open at the end has no ring. With more than :data:`MARKED` trades, the
    marks would hide the line, so it marks none.

    Args:
        panel: The equity chart's panel, on a log scale.
        trades: The trades to draw (:func:`shown`).
        ours: The unit's growth of 1, one more value than its periods.
    """
    if len(trades) > MARKED:
        return
    for first, last in trades:
        panel.figure.dot(panel.x(first), panel.y(math.log10(max(ours[first], 1e-12))), 3, "fc1")
        if last + 1 < len(ours) - 1:  # else it is still open at the end
            end = math.log10(max(ours[last + 1], 1e-12))
            panel.figure.dot(panel.x(last + 1), panel.y(end), 3, "open sc1")
