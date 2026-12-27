"""Which sales of an NFT collection look like wash trades, and its daily bars (#1711).

A wash trade is one that a trader makes with themself, to fake a price or to earn a marketplace's
rewards. :func:`reasons` checks each sale against the sales before it, by version :data:`VERSION`
of the rules. It reads no later sale, so a day's bar never changes. That has a cost: the first sale
of a round trip looks honest until the token comes back.

The rules can't see that two wallets have the same owner. That needs every transfer of ETH
between wallets. Some contracts hold tokens for many people (:data:`SHARED`). The rules can't see
who is behind one, so it is never taken for a trader.
"""

from __future__ import annotations

import math
import statistics
from collections import defaultdict, deque
from collections.abc import Iterable, Sequence
from datetime import UTC, date, datetime, timedelta
from typing import NamedTuple

from open_familyoffice.nft.chain import Sale
from open_familyoffice.store.store import Bar

VERSION = 1  # the rules below; a change to one of them is a new version
LOOKBACK = timedelta(days=30)  # how long a wallet's sales count against it
TRADES = 2  # the trades between two wallets after which the next one is flagged
PRICE_DAYS = 7  # the days before a sale's day whose median price it is compared with
PRICE_SALES = 5  # with fewer sales than this in those days, there is no median to compare with
FAR = 10.0  # a price this many times above or below the median is flagged
LOW = 0.1  # the share of the day's sales at or below the low price
# Blend, Blur's lending contract. A token bought with a loan goes to it, and not to its buyer.
SHARED = frozenset({"0x29469395eaf6f95920e59f858042f0e28d98a20b"})
SELF, RETURNED, PAIR, PRICE = "self", "returned", "pair", "price"  # the reasons, in their order


class _Recent:
    """The times of some events by their key, without those older than :data:`LOOKBACK`."""

    def __init__(self) -> None:
        """Start with no event."""
        self.times: dict[object, deque[int]] = defaultdict(deque)

    def add(self, key: object, time: int) -> None:
        """Record an event.

        Args:
            key: What it is about.
            time: Its time, in POSIX seconds, not before the last one's.
        """
        self.times[key].append(time)

    def count(self, key: object, time: int) -> int:
        """The events of a key in the time before one moment.

        Args:
            key: What they are about.
            time: The moment.

        Returns:
            Their number.
        """
        if key not in self.times:
            return 0
        kept = self.times[key]
        while kept and kept[0] < time - LOOKBACK.total_seconds():
            kept.popleft()
        return len(kept)


def day_of(sale: Sale) -> date:
    """The day of a sale.

    Args:
        sale: The sale.

    Returns:
        Its date, in UTC.
    """
    return datetime.fromtimestamp(sale.time, UTC).date()


def medians(sales: Iterable[Sale]) -> dict[date, float]:
    """The median price that each day's sales are compared with.

    Args:
        sales: One collection's sales.

    Returns:
        For each day with a sale, the median of every sale in the :data:`PRICE_DAYS` days before
        it. A day with fewer than :data:`PRICE_SALES` of them isn't there.
    """
    prices: dict[date, list[float]] = defaultdict(list)
    for sale in sales:
        prices[day_of(sale)].append(sale.eth)
    out = {}
    for day in prices:
        before = [p for n in range(1, PRICE_DAYS + 1) for p in prices.get(day - timedelta(n), ())]
        if len(before) >= PRICE_SALES:
            out[day] = statistics.median(before)
    return out


def reasons(sales: Sequence[Sale]) -> list[str | None]:
    """Why each sale of one collection looks like a wash trade.

    Args:
        sales: The collection's sales, in time order.

    Returns:
        For each sale, the first of these that holds, or None:

        - :data:`SELF`: the seller is the buyer;
        - :data:`RETURNED`: the buyer sold the same token in the time before;
        - :data:`PAIR`: the two wallets traded with each other :data:`TRADES` times before;
        - :data:`PRICE`: the price is :data:`FAR` times the usual one, or a :data:`FAR`-th of it.

        No contract of :data:`SHARED` is a wallet in the first three.
    """
    usual, sold, met = medians(sales), _Recent(), _Recent()
    out: list[str | None] = []
    for sale in sales:
        pair = frozenset((sale.seller, sale.buyer))
        median = usual.get(day_of(sale), sale.eth)
        why = None
        known = not pair & SHARED
        if known and sale.seller == sale.buyer:
            why = SELF
        elif sale.buyer not in SHARED and sold.count((sale.token, sale.buyer), sale.time):
            why = RETURNED
        elif known and met.count(pair, sale.time) >= TRADES:
            why = PAIR
        elif sale.eth > median * FAR or sale.eth < median / FAR:
            why = PRICE
        out.append(why)
        sold.add((sale.token, sale.seller), sale.time)
        met.add(pair, sale.time)
    return out


class Day(NamedTuple):
    """One day's prices of a collection: the sales that count, and the two kinds that don't.

    ``wash`` has the sales whose wallets give the reason. ``far`` has those far from the usual price
    (:data:`PRICE`). Many of these are honest sales of a rare token.
    """

    kept: list[float]
    wash: list[float]
    far: list[float]


def bar(day: date, found: Day) -> Bar:
    """One day of a collection as a bar at the day's start.

    Args:
        day: The day.
        found: Its prices, in ETH.

    Returns:
        The bar. ``sales`` and ``volume_eth`` leave out the flagged sales.
        ``wash_sales`` and ``wash_volume_eth`` count those that their wallets give away, and
        ``far_sales`` and ``far_volume_eth`` those far from the usual price. ``low_eth`` is the
        price that a :data:`LOW` share of the sales is at or below, and ``median_eth`` is the
        median. A day with no sale that counts has neither.
    """
    values = {}
    for prefix, prices in (("", found.kept), ("wash_", found.wash), ("far_", found.far)):
        values[f"{prefix}sales"] = float(len(prices))
        values[f"{prefix}volume_eth"] = math.fsum(prices)
    if prices := sorted(found.kept):
        values["low_eth"] = prices[math.ceil(LOW * len(prices)) - 1]
        values["median_eth"] = statistics.median(prices)
    return Bar(f"{day}T00:00:00+00:00", values)


def bars(sales: Sequence[Sale], first: date, last: date) -> list[Bar]:
    """A collection's daily bars, with one for each day that had no sale.

    Args:
        sales: Its sales in time order, from :data:`LOOKBACK` before ``first`` or earlier.
        first: The first day to give.
        last: The last day to give.

    Returns:
        The bars.
    """
    days = {first + timedelta(n): Day([], [], []) for n in range((last - first).days + 1)}
    pairs = zip(sales, reasons(sales), strict=True)  # pragma: no mutate, equivalent: one length
    for sale, why in pairs:
        if (day := day_of(sale)) in days:
            found = days[day]
            kind = {None: found.kept, PRICE: found.far}.get(why, found.wash)
            kind.append(sale.eth)
    return [bar(day, found) for day, found in days.items()]
