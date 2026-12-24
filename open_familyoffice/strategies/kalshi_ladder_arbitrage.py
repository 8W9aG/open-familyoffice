"""Take the gaps between thresholds of Kalshi's Fed, CPI and payrolls ladders.

Each Kalshi event of these series is a ladder of markets, one for each threshold: "above
4.25%", "above 4.50%", and so on. One number settles them all. So the yes price must fall as
the threshold rises. Saguillo et al. (2025) measure arbitrage between logically linked markets
on Polymarket, and keep only gaps of $0.05 or more on the dollar.

Each day, the rule reads each ladder whose markets close within ``days_to_close`` days. It
reads each market's last traded yes price, when that trade is at most ``fresh`` days old. A
higher threshold's price can be above a lower threshold's by ``gap`` or more. Then the rule
buys yes on the lower and no on the higher. Together they cost 1 less the gap, and at least
one pays $1.
Within a ladder, the pairs are taken from the largest gap down, and each market is in at most
one pair a day. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills each leg apart as a taker, and holds it to its
payout. The replay buys a market at most once.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order

DAYS_TO_CLOSE = 92  # trade only ladders that close within a quarter
FRESH = 3  # the oldest last trade, in days, whose price is read
GAP = 0.05  # the smallest gap that is taken: the paper's $0.05 on the dollar
STAKE = 0.02  # the share of the bankroll for each leg
DIGITS = 9  # a gap is rounded to this many digits, so 0.45 − 0.40 counts as 0.05

# A market id that ends in a threshold: "-T4.25", or "-TN0.1" for −0.1.
_THRESHOLD = re.compile(r"-T(N?)(\d+(?:\.\d+)?)$")


def threshold(market: str) -> float | None:
    """The threshold in a market's id.

    Args:
        market: The market id, such as ``KXFED-25DEC-T4.25``.

    Returns:
        The threshold, negative for a ``TN`` id, or None when the id ends in no threshold.
    """
    found = _THRESHOLD.search(market)
    if found is None:
        return None
    value = float(found.group(2))
    return -value if found.group(1) else value


def pairs(ladder: Sequence[tuple[float, str, float]], gap: float) -> list[tuple[str, str]]:
    """The pairs of one ladder whose prices break the order by ``gap`` or more.

    Args:
        ladder: ``(threshold, market, yes price)`` for each market with a price.
        gap: The smallest gap taken.

    Returns:
        ``(lower market, higher market)`` for each pair taken, from the largest gap down, with
        each market in at most one pair.
    """
    ordered = sorted(ladder)
    found = []
    for i, (low_t, low_m, low_p) in enumerate(ordered):
        for high_t, high_m, high_p in ordered[i + 1 :]:
            size = round(high_p - low_p, DIGITS)
            if high_t > low_t and size >= gap:
                found.append((-size, low_m, high_m))
    used: set[str] = set()
    taken = []
    for _, low_m, high_m in sorted(found):
        if low_m in used or high_m in used:
            continue
        used.update((low_m, high_m))
        taken.append((low_m, high_m))
    return taken


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``fresh``, ``gap`` and ``stake``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    oldest = at - timedelta(days=float(params.get("fresh", FRESH)))
    gap = float(params.get("gap", GAP))
    stake = float(params.get("stake", STAKE))
    ladders: dict[tuple[str, datetime], list[tuple[float, str, float]]] = defaultdict(list)
    for c in open_:
        level = threshold(c.market)
        if level is None or not c.trades or c.closes - at > window:
            continue
        last = c.trades[-1]
        if last.time >= oldest:
            ladders[(c.series, c.closes)].append((level, c.market, last.price))
    orders = []
    for ladder in ladders.values():
        for low, high in pairs(ladder, gap):
            orders += [Order(low, YES, stake), Order(high, NO, stake)]
    return orders, state
