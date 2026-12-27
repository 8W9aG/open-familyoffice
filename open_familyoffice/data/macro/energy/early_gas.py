"""The stored lines of EIA's gas report that count too early, left out of each read (#4478).

The store only adds lines. So a line that an earlier version of the fetcher dated too early stays
in its file, beside the right one. There are two kinds:

- **The report of 12 February 2010.** A snowstorm closed the federal government, and the report
  came out on the Friday, not on the Thursday. The bars at :data:`SNOW` are a day early.
- **The change to five regions.** The restated history came out at :data:`revisions.REGIONS_OUT`.
  Lines of the weeks before count it from the last report of three regions, at :data:`LAST_THREE`,
  three days earlier.

The store's files keep these lines. ``Store.records`` leaves them out.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.macro.nyse_calendar import ET
from open_familyoffice.store.records import KNOWN

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "macro-calendar"
SYMBOLS = frozenset({"ngs.release", "ngs.storage"})
# The usual time of the report that the snowstorm moved, as its bars have it.
SNOW = datetime(2010, 2, 11, 10, 30, tzinfo=ET).astimezone(UTC).isoformat()
# When the last report of three regions came out.
LAST_THREE = datetime(2015, 11, 13, 10, 30, tzinfo=ET).astimezone(UTC)


def _early(line: dict[str, Any]) -> bool:
    """Whether a line of the gas report counts from before its value came out.

    Args:
        line: The line.

    Returns:
        True for a bar at :data:`SNOW`, and for an earlier week's value known from
        :data:`LAST_THREE`.
    """
    if line["time"] == SNOW:
        return True
    restated = bool(line["values"].get(KNOWN) == LAST_THREE.timestamp())
    return restated and line["time"] != LAST_THREE.isoformat()


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with none of the gas report that counts too early.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. Another series gives ``lines`` itself.
    """
    if source.dataset != DATASET or source.symbol not in SYMBOLS:
        return lines
    return [line for line in lines if not _early(line)]
