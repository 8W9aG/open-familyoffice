"""Matching sells with the buys they dispose of, under each regime's rules (#9).

:func:`first_in` matches first in, first out, as the US, Australia and New Zealand do, with
the US wash-sale rule when asked. :func:`uk_matching` follows the UK's order: same-day buys,
then buys in the next 30 days, then the Section 104 pool (HS284). Both give a :class:`Gain`
per sell, which :mod:`open_familyoffice.costs.tax` taxes.
"""

from __future__ import annotations

import math
from bisect import bisect_left, bisect_right
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta

SECURITY = "security"  # a share, a fund, a coin or an option on one: the capital gains rules
FUTURE = "future"  # a regulated future, or an option on a future or a broad index (US §1256)
BET = "bet"  # a bet with a bookmaker or a bet exchange
PREDICTION = "prediction"  # a prediction-market contract
SPREAD_BET = "spread bet"  # a UK spread bet
KINDS = (SECURITY, FUTURE, BET, PREDICTION, SPREAD_BET)

WASH_DAYS = 30  # the US wash-sale window, and the UK's bed-and-breakfast window, in days
# Sums of many fractional fills drift by a few units in the last place. So a sell may exceed
# the units held by this share of them, at least 1 unit's share, and still close them (#1383).
DRIFT = 1e-9


@dataclass(frozen=True)
class Trade:
    """One buy or sell of an asset.

    Attributes:
        asset: The asset's id, such as a ticker. Buys and sells of one asset are matched,
            within one ``contract``.
        day: The trade date.
        quantity: The units, positive for a buy and negative for a sell. A sell may not
            exceed the units held: short sales are out of scope.
        price: The price of one unit.
        costs: The fees of the trade, which add to a buy's cost and reduce a sell's proceeds.
        kind: One of :data:`KINDS` other than :data:`BET` and :data:`PREDICTION`.
        contract: Which delivery contract of a future it trades, as the ordinal of the day on
            which its series rolled into it (``fees.ledger``, #4033). It is 0 for any other
            asset, and before a series' first roll.
    """

    asset: str
    day: date
    quantity: float
    price: float
    costs: float = 0.0
    kind: str = SECURITY
    contract: int = 0

    @property
    def held_as(self) -> tuple[str, int]:
        """What a sell is matched on: two delivery contracts of a future are two assets (#4033)."""
        return self.asset, self.contract


@dataclass(frozen=True)
class Payoff:
    """The net result of one settled bet or contract: the return less the stake.

    Attributes:
        day: The day it settled.
        amount: The net result, after the venue's commission, negative for a loss.
        kind: :data:`BET` or :data:`PREDICTION`.
    """

    day: date
    amount: float
    kind: str = BET


@dataclass(frozen=True)
class Gain:
    """A gain or loss realised by matching a sell with the units it disposed of.

    Attributes:
        asset: The asset's id.
        day: The day of the sell.
        amount: The proceeds less the cost, negative for a loss.
        held: The days held, from the earliest matched buy, or None when the UK's pool
            matched it, where holding periods don't matter.
        acquired: The day of the earliest matched buy, or None for the UK's pool.
        kind: The trade's kind.
        deferred: The part of this loss that a wash sale deferred into other units' cost,
            which ``amount`` leaves out. Never negative.
        inherited: The losses that earlier wash sales deferred into the units sold, which
            ``amount`` includes. Never negative.
    """

    asset: str
    day: date
    amount: float
    held: int | None
    acquired: date | None
    kind: str = SECURITY
    deferred: float = 0.0
    inherited: float = 0.0

    @property
    def result(self) -> float:
        """The money made or lost on the units sold, whatever the tax rules defer."""
        return self.amount - self.deferred + self.inherited


@dataclass
class _Lot:
    """Units bought together, as first-in-first-out matching holds them."""

    day: date
    quantity: float
    cost: float  # the cost of the units left, fees and any deferred loss included
    since: date  # the holding period's start: earlier when a wash sale adds to it
    inherited: float = 0.0  # the deferred loss in ``cost`` of the units left
    replaced: float = 0.0  # the units that have replaced a wash-sale loss already


def reinvested(target: Mapping[str, float], units: dict[str, float],
               dividends: Mapping[str, Mapping[datetime, float]],
               closes: Mapping[str, Mapping[datetime, float]], start: datetime,
               end: datetime) -> list[Trade]:  # fmt: skip
    """The buys that reinvest a period's dividends in each long position.

    A backtest's weights reinvest each dividend, so its units must buy it too. Otherwise a
    later sale would sell units the trades never bought (#821).

    Args:
        target: Each ticker's weight over the period. Only a positive weight is long.
        units: Each ticker's units held. This adds the units each buy takes.
        dividends: Each ticker's dividends a unit, by the time they went ex.
        closes: Each ticker's closes, by time.
        start: The period's start.
        end: The period's end, whose close each buy takes, with no fee.

    Returns:
        One buy for each long ticker with a dividend that went ex after ``start`` and by
        ``end``.
    """
    buys = []
    for t in [t for t, w in target.items() if w > 0]:  # each long position, bought by now
        if paid := sum(d for x, d in dividends.get(t, {}).items() if start < x <= end):
            units[t] += (extra := units[t] * paid / closes[t][end])
            buys.append(Trade(t, end.date(), extra, closes[t][end]))
    return buys


def _check(trades: Sequence[Trade]) -> list[Trade]:
    """The trades in date order, buys before sells on the same day, after checking them.

    Args:
        trades: The trades, in any order.
    """
    for t in trades:
        if t.kind not in (SECURITY, FUTURE, SPREAD_BET):
            raise ValueError(f"a trade's kind must be a security, a future or a spread bet: "
                             f"{t.kind!r}")  # fmt: skip
        for name, value in (("quantity", t.quantity), ("price", t.price), ("costs", t.costs)):
            if not math.isfinite(value):
                raise ValueError(f"a trade's {name} is not a finite number: {value}")
        if t.price < 0 or t.costs < 0 or t.quantity == 0:
            raise ValueError(f"a trade needs a price and costs not below 0, and units: {t}")
    return sorted(trades, key=_order)


def _order(t: Trade) -> tuple[date, bool]:
    """A trade's place: by day, and on one day the buys before the sells.

    Args:
        t: The trade.
    """
    return t.day, t.quantity < 0  # pragma: no mutate, equivalent: no trade has 0 units


def first_in(trades: Sequence[Trade], wash: bool = False) -> list[Gain]:
    """Match each sell with the oldest units held, first in, first out.

    Args:
        trades: The trades of every asset, in any order.
        wash: Whether to apply the US wash-sale rule (Pub 550). A loss is deferred when the
            same asset is bought within :data:`WASH_DAYS` days before or after the sell, by
            units that the sell didn't dispose of and that haven't replaced a loss already.
            The deferred loss adds to those units' cost, and the sold units' holding period
            adds to theirs.

    Returns:
        The realised gains, one per sell, in date order. A malformed trade, or a sell
        beyond the units held, raises ValueError from the helpers.
    """
    ordered = _check(trades)
    lot_of = {id(t): _Lot(t.day, t.quantity, t.quantity * t.price + t.costs, t.day)
              for t in ordered if t.quantity > 0}  # fmt: skip
    held: dict[tuple[str, int], list[_Lot]] = {}
    gains: list[Gain] = []
    for t in ordered:
        lots = held.setdefault(t.held_as, [])
        if t.quantity > 0:
            lots.append(lot_of[id(t)])
            continue
        sold = -t.quantity
        cost, inherited, since, used = _take(lots, t)
        amount = sold * t.price - t.costs - cost
        deferred = 0.0
        if wash and amount < 0:
            others = [lot_of[id(b)] for b in ordered if b.quantity > 0 and b.held_as == t.held_as
                      and abs(b.day - t.day) <= timedelta(days=WASH_DAYS)
                      and lot_of[id(b)] not in used]  # fmt: skip
            deferred = _defer(others, sold, -amount, t.day - since)
        gains.append(Gain(t.asset, t.day, amount + deferred, (t.day - since).days, since,
                          t.kind, deferred, inherited))  # fmt: skip
    return gains


def _over(sold: float, held: float, size: float) -> bool:
    """Whether a sell's units exceed the units held by more than rounding drift (#1383).

    The drift grows with the units that the sums move. A pair with a small price trades
    millions of units at a time, such as JPYUSD at about 0.006. The 30-day rule can take
    most of such a sell. Then the rest can be 1e-8 units more than a nearly empty pool.
    So the tolerance also scales with the size of the whole sell.

    Args:
        sold: The units the sell takes.
        held: The units held.
        size: The sell's whole units, before other rules took part of them.

    Returns:
        True when ``sold`` is over ``held`` by more than :data:`DRIFT` of the largest of
        ``held``, ``size`` and 1.
    """
    return sold > held + DRIFT * max(held, size, 1.0)  # pragma: no mutate, equivalent: a bound


def _take(lots: list[_Lot], sell: Trade) -> tuple[float, float, date, list[_Lot]]:
    """Take a sell's units from the oldest lots, and remove the lots it empties.

    Returns:
        The cost of the units taken, the deferred losses in that cost, the earliest start of
        their holding periods, and the lots they came from.

    Raises:
        ValueError: The sell exceeds the units held.

    Args:
        lots: The asset's lots held, oldest first. Emptied lots are removed.
        sell: The sell.
    """
    held = sum(lot.quantity for lot in lots)
    if _over(-sell.quantity, held, -sell.quantity):  # pragma: no mutate, equivalent: size is sold
        raise ValueError(f"a sell of {-sell.quantity} {sell.asset} exceeds the units held on "
                         f"{sell.day}")  # fmt: skip
    left = min(-sell.quantity, held)  # within the drift, the sell closes what is held
    cost = inherited = 0.0
    since = sell.day
    used: list[_Lot] = []
    # Take whole lots oldest first, and part of the last one. A part takes its share of the
    # lot's cost and of any loss deferred into it, and leaves the rest in the lot.
    while left > 1e-12:  # pragma: no mutate, equivalent: a tolerance
        lot = lots[0]
        take = min(lot.quantity, left)
        left -= take
        part = take / lot.quantity
        cost += lot.cost * part
        inherited += lot.inherited * part
        lot.cost -= lot.cost * part
        lot.inherited -= lot.inherited * part
        lot.quantity -= take
        since = min(since, lot.since)
        used.append(lot)
        if lot.quantity <= 1e-12:  # pragma: no mutate, equivalent: a tolerance
            lots.pop(0)
    return cost, inherited, since, used


def _defer(lots: list[_Lot], sold: float, loss: float, period: timedelta) -> float:
    """The part of a wash-sale ``loss`` deferred into replacement ``lots``, earliest first.

    Each replacement unit takes its share of the loss into its cost, and its holding period
    starts ``period`` earlier, the sold units' holding period.

    Args:
        lots: The replacement lots, in date order.
        sold: The units sold.
        loss: The loss, as a positive number.
        period: The sold units' holding period.
    """
    deferred, need = 0.0, sold
    for lot in lots:
        take = min(lot.quantity - lot.replaced, need)
        if take <= 1e-12:
            continue
        share = loss * take / sold
        lot.cost += share
        lot.inherited += share
        lot.replaced += take
        lot.since = min(lot.since, lot.day - period)
        deferred += share
        need -= take
    return deferred


def _wash(ordered: list[Trade], free: dict[int, float]) -> dict[int, float]:
    """Match each sell with the buys of its day, then of the next :data:`WASH_DAYS` days.

    Each asset's buys are in date order, so a sell finds its window by bisection (#859).

    Args:
        ordered: The trades, in date order (:func:`_check`).
        free: Each trade's units not matched yet. This takes the units it matches.

    Returns:
        Each sell's cost from the same-day and 30-day rules, by ``id``.
    """
    buys: dict[tuple[str, int], list[Trade]] = {}
    for t in ordered:
        if t.quantity > 0:  # pragma: no mutate, equivalent: no trade has 0 units
            buys.setdefault(t.held_as, []).append(t)
    days = {key: [b.day for b in bs] for key, bs in buys.items()}
    matched = {}
    for t in ordered:
        if t.quantity > 0:  # pragma: no mutate, equivalent: no trade has 0 units
            continue
        cost, mine = 0.0, buys.get(t.held_as, [])
        lo = bisect_left(days.get(t.held_as, []), t.day)
        hi = bisect_right(days.get(t.held_as, []), t.day + timedelta(days=WASH_DAYS))
        for b in mine[lo:hi]:  # the same day first, then the next 30 days, earliest first
            take = min(free[id(b)], free[id(t)])
            cost += (b.price + b.costs / b.quantity) * take
            free[id(b)] -= take
            free[id(t)] -= take
        matched[id(t)] = cost
    return matched


def uk_matching(trades: Sequence[Trade]) -> list[Gain]:
    """Match each sell under the UK's rules: same day, then the next 30 days, then the pool.

    HS284: shares bought on the day of the sell match first, then shares bought in the
    :data:`WASH_DAYS` days after it, earliest first. The rest match the Section 104 pool at
    its average cost. Holding periods don't matter in the UK, so a gain's ``held`` is None.

    Args:
        trades: The trades of every asset, in any order.

    Returns:
        The realised gains, one per sell, in date order.

    Raises:
        ValueError: A trade is malformed, or a sell exceeds the units held.
    """
    ordered = _check(trades)
    # Units of each buy that a later rule has not matched yet: the 30-day rule takes them
    # before they reach the pool.
    bought = [t for t in ordered if t.quantity > 0]  # pragma: no mutate, equivalent: no 0 units
    free = {id(t): t.quantity for t in bought}
    for t in ordered:
        if t.quantity < 0:  # pragma: no mutate, equivalent: no trade has 0 units
            free[id(t)] = -t.quantity  # the units of the sell left for the pool
    matched = _wash(ordered, free)
    pool: dict[tuple[str, int], list[float]] = {}  # each asset's Section 104 units and cost
    gains: list[Gain] = []
    for t in ordered:
        units, cost = pool.setdefault(t.held_as, [0.0, 0.0])
        if t.quantity > 0:  # pragma: no mutate, equivalent: no trade has 0 units
            pool[t.held_as] = [units + free[id(t)],
                             cost + free[id(t)] * (t.price + t.costs / t.quantity)]  # fmt: skip
            continue
        if _over(free[id(t)], units, -t.quantity):
            raise ValueError(f"a sell of {-t.quantity} {t.asset} exceeds the units held on "
                             f"{t.day}")  # fmt: skip
        rest = min(free[id(t)], units)  # within the drift, the sell empties the pool
        share = cost * rest / units if rest > 1e-12 else 0.0  # pragma: no mutate, a tolerance
        pool[t.held_as] = [units - rest, cost - share]
        amount = -t.quantity * t.price - t.costs - matched[id(t)] - share
        gains.append(Gain(t.asset, t.day, amount, None, None, t.kind))
    return gains
