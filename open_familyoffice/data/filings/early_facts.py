"""The company facts whose period ends after their own filing, left out of each read (#4816).

``xbrl.facts`` leaves out a fact that isn't ``xbrl.reported``: its period had not ended when its
filing came (#4805). Some filers write a wrong year, such as American Airlines' share count for
2027-07-17, filed in July 2026. Others date a share count at the end of a month and file it a few
days before. A rule that reads the newest period would keep the first kind for a year. A store
that an earlier pull filled still holds such facts, and a pull never removes a stored line. So
``Store.records`` leaves these lines out too. Then every store gives the same run.

Before #4805, the fetcher dropped a later filing that repeated the early value. Raytheon's 10-Ks
did so for three dividends, and Raytheon is delisted, so no pull adds them. A store needs those
lines from ``migrations.append_revisions`` (#4994).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings import xbrl
from open_familyoffice.store.records import KNOWN

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "sec-xbrl"  # the dataset of the company facts


def _filed(known: float) -> str:
    """The filing date of a fact, from when the fetcher made it public.

    This undoes ``fetchers.fred_known``: 00:00 UTC on the day after the filing.

    Args:
        known: The fact's :data:`KNOWN`, in seconds since 1970.

    Returns:
        The date, YYYY-MM-DD.
    """
    return (datetime.fromtimestamp(known, UTC) - timedelta(days=1)).date().isoformat()


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with no fact whose period ends after its filing.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A line with no :data:`KNOWN` has no filing date, so
        it stays. A series of another dataset gives ``lines`` itself.
    """
    if source.dataset != DATASET:
        return lines
    return [
        line
        for line in lines
        if (known := line["values"].get(KNOWN)) is None
        or xbrl.reported(line["time"], _filed(known))
    ]
