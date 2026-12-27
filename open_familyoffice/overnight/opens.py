"""Fill a daily strategy's orders at the open, in place of the close (#2092).

By default, a daily rule acts at the start of day t, reads the bars to t-1, and fills at t's
close. With ``fill: open`` it acts at 09:30 in New York on day t and fills at t's ``Open``. So
it reads the same daily bars, and also what the night brought, such as ``gdelt`` batches up to
09:30. Yahoo's daily bar is public a day after its own time (``fetchers.BACKFILL``). So at
09:30 the rule can't see the bar of day t, or the open that its order fills at.

:func:`at_open` moves each bar to 09:30 and puts its open in place of its close. The harness's
market and its benchmark's market both call it, so a period runs from one open to the next for
both. The tick fills at the close, so :func:`check` refuses a live strategy with ``fill: open``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, time
from pathlib import Path
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.fields import RegistryError, choice

if TYPE_CHECKING:  # units reads this module
    from open_familyoffice.units import Registry, Strategy, Ticker

AT_CLOSE, AT_OPEN = "close", "open"
FILLS = (AT_CLOSE, AT_OPEN)  # the price of the day's bar that an order fills at
NEW_YORK = ZoneInfo("America/New_York")
OPENING = time(9, 30)  # NYSE's and Nasdaq's open in New York
# The markets whose USD tickers open then.
MARKETS = ("equities", "bonds", "commodities", "real estate")
Parsed = list[tuple[datetime, dict[str, float]]]  # each bar's time and fields


def opening(stamp: datetime) -> datetime:
    """The New York open of a daily bar's trading date.

    Args:
        stamp: The daily bar's stamp, with a time zone.

    Returns:
        09:30 in New York on that date, in UTC.

    Examples:
        >>> opening(datetime(2024, 7, 1, 4, tzinfo=UTC)).isoformat()
        '2024-07-01T13:30:00+00:00'
    """
    return datetime.combine(trading_date(stamp), OPENING, NEW_YORK).astimezone(UTC)


def at_open(bars: Sequence[tuple[datetime, Mapping[str, float]]]) -> Parsed:
    """Daily bars as a run that fills at the open trades them.

    Args:
        bars: Each bar's stamp and fields.

    Returns:
        Each bar at its day's open, with its open as its close. A bar with no open has no
        price then, so the market carries the open before it.
    """
    from open_familyoffice.data.markets.actions import (
        CLOSE,  # actions reads the store, which reads units
    )

    out: Parsed = []
    for stamp, values in bars:
        kept = {k: v for k, v in values.items() if k != CLOSE}
        if "Open" in values:
            kept[CLOSE] = values["Open"]
        out.append((opening(stamp), kept))
    return out


def priced(bars: Parsed, fill: str) -> Parsed:
    """The bars as a run trades them, by where its orders fill.

    Args:
        bars: Each bar's stamp and fields.
        fill: One of :data:`FILLS`.

    Returns:
        The bars unchanged, or at the open (:func:`at_open`).
    """
    return at_open(bars) if fill == AT_OPEN else bars


def parse(path: Path, data: Mapping[str, Any], rule: Any) -> str:
    """Read a strategy's ``fill`` field, and check its horizon, status and rule against it.

    Args:
        path: The strategy's file.
        data: The strategy's fields.
        rule: Its checked rule, or None.

    Returns:
        One of :data:`FILLS`, :data:`AT_CLOSE` by default.

    Raises:
        RegistryError: ``fill: open`` is on a strategy that isn't daily or is live, or the
            rule reads ``overnight_news`` without it.
    """
    from open_familyoffice.rules.spec import uses

    fill = choice(path, "fill", data.get("fill", AT_CLOSE), FILLS)
    if fill == AT_OPEN and data["horizon"] != "daily":
        raise RegistryError(f"{path}: fill: open needs horizon: daily")
    if fill == AT_OPEN and data["status"] == "live":
        raise RegistryError(f"{path}: fill: open can't be live: the tick fills at the close")
    if fill == AT_CLOSE and uses(rule, "overnight_news"):
        raise RegistryError(f"{path}: overnight_news is known at the open, so it needs fill: open")
    return fill


def _opens(ticker: Ticker) -> bool:
    """Whether a ticker opens at 09:30 in New York.

    Args:
        ticker: The ticker.

    Returns:
        True for a USD ticker in one of :data:`MARKETS`.
    """
    return ticker.currency == "USD" and ticker.market in MARKETS


def check(registry: Registry, strategy: Strategy) -> None:
    """Check that each ticker of a ``fill: open`` strategy, and its benchmark, opens at 09:30.

    Args:
        registry: The registry.
        strategy: The strategy.

    Raises:
        RegistryError: A ticker doesn't open then, or a portfolio holds the strategy. A
            portfolio fills every holding at the close.
    """
    if strategy.fill == AT_CLOSE:
        return
    named = [*strategy.tickers, *([strategy.benchmark] if strategy.benchmark else [])]
    if bad := [t for t in named if t in registry.tickers and not _opens(registry.tickers[t])]:
        raise RegistryError(f"strategies/{strategy.id}: fill: open needs tickers that open at "
                            f"09:30 in New York, not {', '.join(bad)}")  # fmt: skip
    for p in registry.portfolios.values():
        if any(h.strategy == strategy.id for h in p.holdings):
            raise RegistryError(f"portfolios/{p.id}: {strategy.id} fills at the open, and a "
                                "portfolio fills at the close")  # fmt: skip
