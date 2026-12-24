"""One Commitments of Traders report a week, also since the CFTC publishes two (#3979).

From the report of Monday 14 December 2026, the CFTC publishes two reports a week
(:mod:`open_familyoffice.data.macro.cot_calendar`). Each rule that reads the positions counts
its windows in reports, and means weeks: 156 reports are three years. With both reports,
the same window would fall to a year and a half, and no backtest tested such a rule.

So a read leaves out the first report of each week, with Monday's positions. It keeps the second,
which comes out on the Friday, as the weekly report did. The ``release`` series keeps both,
because each release is an event of its own.

The store's files keep both reports. ``Store.records`` leaves the first out.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.macro.cot_calendar import DATASET, RELEASE, midweek

if TYPE_CHECKING:
    from open_familyoffice.units import Source


def weekly(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series of positions, with one report a week.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them. A line's time is its release.

    Returns:
        The other lines, in the same order. A series of another dataset, and ``release``, give
        ``lines`` itself.
    """
    if source.dataset != DATASET or source.symbol == RELEASE:
        return lines
    return [line for line in lines if not midweek(datetime.fromisoformat(line["time"]))]
