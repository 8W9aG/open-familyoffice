"""The fetcher of the UK mortgage rate, so a strategy can read it (#1714).

``scripts/property_pull.py`` made the first history, and :func:`releases.rate` adds each new
month and keeps the file that has it. This fetcher calls the same code. So the tick, a local
backtest and the daily pull of :mod:`releases` make the same bars. After one of them pulls the
rate, the others find it not due that day.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.store.store import Bar

DATASET = "bank-of-england-rates"


def fetch(symbol: str, horizon: str, last: str | None, root: Path = Path()) -> list[Bar]:
    """Pull the new months of the mortgage rate.

    Args:
        symbol: The Bank's code of the series. Only :data:`files.MORTGAGE` has a history here.
        horizon: Unused: the series is monthly.
        last: Unused: :func:`releases.rate` finds the last bar in the store.
        root: The store's root, which the tick passes (``fetchers.ROOTED``). The default, the
            current folder, only lets the function have the type of a fetcher.

    Returns:
        The new bars: none when no month is new.

    Raises:
        ValueError: The symbol is another series, or the store has no first history.
    """
    del horizon, last
    from open_familyoffice.property import files, releases  # releases imports the tick

    if symbol != files.MORTGAGE:
        raise ValueError(f"{DATASET} has no series {symbol!r}, only {files.MORTGAGE}")
    return releases.rate(root, datetime.now(UTC), files.opened)
