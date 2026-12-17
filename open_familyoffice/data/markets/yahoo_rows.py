"""How a row of a Yahoo frame becomes a bar: its time in UTC, and the fields that it keeps.

``fetchers.yahoo`` reads these. They are apart from it so that ``fetchers`` stays short.
"""

from __future__ import annotations

import math
from datetime import UTC
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

# Yahoo's event fields. A bar keeps one only when it is not 0, that is, on an ex-date (#272).
YAHOO_ACTIONS = ("Dividends", "Stock Splits")


def utc(stamp: pd.Timestamp) -> str:
    """A pandas timestamp as an ISO 8601 time in UTC. A time with no zone is taken as UTC.

    Args:
        stamp: The timestamp.

    Returns:
        The time.
    """
    utc = stamp.tz_localize(UTC) if stamp.tzinfo is None else stamp.tz_convert(UTC)
    return str(utc.isoformat())


def kept(name: str, value: float) -> bool:
    """Whether a Yahoo field goes into its bar: not NaN, and not an event field of 0.

    Args:
        name: The field's name.
        value: Its value.

    Returns:
        True to keep it.
    """
    return math.isfinite(value) and not (name in YAHOO_ACTIONS and value == 0)
