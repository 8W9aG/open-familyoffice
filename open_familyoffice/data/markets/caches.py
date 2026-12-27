"""The documents that fetchers keep between series, which each tick must read afresh.

Several series come from one large document, such as a quarter's Form 13F archive. So their
fetchers keep it in memory. The tick runs in a process that can serve more than one tick. It
calls :func:`clear` first, so that no series reads a document of an earlier tick.
"""

from __future__ import annotations

from open_familyoffice.art import masterworks
from open_familyoffice.data.filings import holdings, insiders
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.filers import holdings as filer_holdings
from open_familyoffice.data.markets.filers import sizes as filer_sizes


def clear() -> None:
    """Forget every kept document."""
    fetchers.clear_xbrl()
    insiders.clear()
    filer_holdings.clear()
    filer_sizes.clear()
    holdings.clear()
    masterworks.READER.clear()
