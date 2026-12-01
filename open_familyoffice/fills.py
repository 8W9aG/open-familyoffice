"""Fill rules for the harness: volume caps (#383) and trade-through limit fills (#439).

``harness.simulate`` caps each fill at :data:`stress.PARTICIPATION` of its bar's volume (#383).
For maker orders, :func:`limit_fill` fills only when the next bar trades strictly through the
limit, never on a touch (#439).
"""

from __future__ import annotations

import math
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.evaluation import WARNING, Check
from open_familyoffice.stress import PARTICIPATION

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market

LIMIT_WARNING = f"{WARNING} (#439)"


def capped(m: Market, ticker: str, at: datetime, quantity: float) -> tuple[float, float | None]:
    """A fill's quantity, at most :data:`stress.PARTICIPATION` of its bar's volume (#383).

    Args:
        m: The market.
        ticker: The ticker.
        at: The bar's time, when the fill trades.
        quantity: The quantity the policy wants.

    Returns:
        The quantity to fill, and the wanted quantity's share of the bar's volume. The share
        is None when the bar has no volume, or a volume of 0, and then nothing is capped.
    """
    volume = m.volumes.get(ticker, {}).get(at)
    if not volume or volume < 0:
        return quantity, None
    # Futures bar volume is in contracts while quantity is in underlying units (#652).
    capacity = volume * m.multipliers.get(ticker, 1.0)
    return min(quantity, PARTICIPATION * capacity), quantity / capacity


def trades_through(side: float, limit: float, high: float, low: float) -> bool:
    """Whether a bar trades strictly through a resting limit order (#439).

    Highs and lows are noisy, so a limit order that only touches the bar's range may not have
    filled. A buy limit (``side > 0``) fills only when ``low < limit``, never at
    ``low == limit``. A sell limit (``side < 0``) fills only when ``high > limit``, never at
    ``high == limit``.

    Args:
        side: Positive for a buy limit, negative for a sell limit.
        limit: The resting limit price.
        high: The next bar's high price.
        low: The next bar's low price.

    Returns:
        True when the bar trades strictly through ``limit``.

    Raises:
        ValueError: ``side`` is 0, any price isn't finite, or ``low > high``.
    """
    if not math.isfinite(side) or side == 0:
        raise ValueError(f"side must be a finite non-zero number: {side}")
    if not (math.isfinite(limit) and math.isfinite(high) and math.isfinite(low)):
        raise ValueError(f"limit, high and low must be finite: {limit}, {high}, {low}")
    if low > high:
        raise ValueError(f"low {low} exceeds high {high}")
    return low < limit if side > 0 else high > limit


def limit_fill(
    m: Market, ticker: str, at: datetime, side: float, limit: float
) -> tuple[bool, bool]:
    """Whether a resting limit order fills on bar ``at``, or only touches ``limit`` (#439).

    Args:
        m: The market, with each ticker's highs and lows.
        ticker: The ticker.
        at: The next bar's time, whose range decides the fill.
        side: Positive for a buy limit, negative for a sell limit.
        limit: The resting limit price.

    Returns:
        ``(filled, touched_only)``. Missing high or low gives ``(False, False)`` so a bar
        without a range never fills a maker order optimistically.
    """
    high = m.highs.get(ticker, {}).get(at)
    low = m.lows.get(ticker, {}).get(at)
    if high is None or low is None:
        return False, False
    if trades_through(side, limit, high, low):
        return True, False
    touched = low == limit if side > 0 else high == limit
    return False, touched


def limit_check(unfilled: int, touched: int) -> Check:
    """A warning reporting resting limit orders that didn't trade through (#439).

    Args:
        unfilled: How many maker orders didn't fill because the next bar didn't trade through.
        touched: How many of those touched the limit price without trading through it.

    Returns:
        The check, named ``limit fills``. It never changes the verdict.
    """
    if not unfilled:
        return Check(
            "limit fills",
            True,
            f"{LIMIT_WARNING}: every maker order traded through its limit",
        )
    return Check(
        "limit fills",
        False,
        f"{LIMIT_WARNING}: {unfilled} maker orders didn't fill "
        f"({touched} touched the limit without trading through)",
    )
