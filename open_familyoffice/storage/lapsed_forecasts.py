"""The surprises against a forecast that had lapsed, left out of each read (#4342).

A surprise in ``release-forecasts`` is a release's print less the median that Kalshi's prices
implied just before it. In the shutdown of October and November 2025, the agencies published
late. But Kalshi's markets closed on the day that was scheduled first. So the stored forecast was
8 to 48 days old at the settlement, and it was not the market's last view before the print. Two of
the events also settled with no release on the calendar for them, so their "actual" is not that
release's print.

The evidence is FRED's release calendar (``macro-calendar``), read on 2026-12-25. No release came
out on the day of any forecast listed here. The other 132 of the 136 surprises stored then have a
release on the day of their forecast. The fetcher now makes the same test
(:mod:`open_familyoffice.data.macro.release_forecasts`), so it gives no new bar of this kind.

The forecasts themselves stay. Each was known at its cutoff, when no calendar could yet say that
the release would not come.

The store's files keep these bars as the fetcher made them. ``Store.records`` leaves them out.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.macro.nyse_calendar import ET

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "release-forecasts"
FORECAST, SURPRISE = "forecast", "surprise"  # the two series of each family
FORECAST_TIME = "forecast_time"  # the field with the forecast's cutoff, in seconds since 1970
# The day in New York of each forecast that lapsed, by the symbol of its surprise.
LAPSED: Mapping[str, frozenset[date]] = {
    f"cpi.{SURPRISE}": frozenset({
        date(2025, 10, 15),  # the release came out on 2025-10-24
        date(2025, 11, 13),  # settled on 2025-11-21, and the next release was on 2025-12-18
    }),
    f"payrolls.{SURPRISE}": frozenset({date(2025, 10, 3)}),  # it came out on 2025-11-20
    # Settled on 2025-11-24, and the next release was on 2025-12-23.
    f"gdp.{SURPRISE}": frozenset({date(2025, 10, 30)}),
}  # fmt: skip


def forecast_day(cutoff: datetime) -> date:
    """The day of a forecast in New York, where the releases come out.

    Args:
        cutoff: The forecast's cutoff, with a zone.

    Returns:
        The day.
    """
    return cutoff.astimezone(ET).date()


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series of surprises, with none against a lapsed forecast.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A series with no lapsed forecast gives ``lines``
        itself.
    """
    days = LAPSED.get(source.symbol) if source.dataset == DATASET else None
    if days is None:
        return lines
    kept = []
    for line in lines:
        seconds = line["values"][FORECAST_TIME]
        cutoff = datetime.fromtimestamp(seconds, UTC)  # pragma: no mutate, equivalent: same instant
        if forecast_day(cutoff) not in days:
            kept.append(line)
    return kept
