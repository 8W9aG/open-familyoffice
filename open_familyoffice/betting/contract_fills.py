"""How a contract order buys and how a position sells, at the trades after a decision.

There is no historical order book of Kalshi's or Polymarket's contracts, so the trades are
the only evidence of a price. :func:`fill` buys at later trades, as a taker or as a maker.
:func:`sell` sells at later trades as a taker. :mod:`event_replay` calls both (#1496).
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from open_familyoffice.betting.event_contracts import YES, Contract, Order
from open_familyoffice.costs.costs import VENUES, FeeAt
from open_familyoffice.fees.rules import Fee

FILL_WINDOW = timedelta(days=1)  # how long after a daily decision an order can still fill


@dataclass(frozen=True)
class Fill:
    """What an order bought.

    Attributes:
        quantity: The contracts bought.
        cost: The money paid, with the fees.
        fees: The fees in it.
        last: The time of the last trade that filled, or None when nothing filled.
        legs: Each filled trade's ``(time, cost_with_fee)`` in time order (#3125).
    """

    quantity: float
    cost: float
    fees: float
    last: datetime | None = None
    legs: tuple[tuple[datetime, float], ...] = ()


@dataclass(frozen=True)
class Sale:
    """What a sale sold.

    Attributes:
        quantity: The contracts sold.
        proceeds: The money received, less the fees.
        fees: The fees in it.
        legs: Each sold trade's ``(time, quantity_sold)`` in time order (#3125).
    """

    quantity: float
    proceeds: float
    fees: float
    legs: tuple[tuple[datetime, float], ...] = ()


@dataclass
class Pending:
    """An order with ``until`` whose part that is not filled stays on the book.

    Attributes:
        order: The order.
        contract: Its contract.
        until: When it leaves the book: its ``until``, or the next event for a taker (#2852).
        left: The budget that is left to spend, before fees.
        since: None before its first step. Else the end of its last step, from which it
            fills next.
    """

    order: Order
    contract: Contract
    until: datetime
    left: float
    since: datetime | None = None


def venue_fee(contract: Contract, fee: Fee | None) -> FeeAt:
    """The fee of each of a contract's fills, by the time of the fill (#2507, #2513).

    Args:
        contract: The contract.
        fee: The run's fee for every fill, or None for the fee of the contract's venue.

    Returns:
        ``fee`` at every time when it is given. Otherwise the fee that the venue's schedule
        gives this contract at each time (:meth:`~open_familyoffice.costs.costs.CostModel.fee_at`).
    """
    if fee is not None:
        return lambda _when: fee
    return VENUES[contract.venue].fee_at(contract.opened)


def _fee_at(fee: Fee | None, fee_at: FeeAt | None) -> FeeAt:
    """The fee of a fill at each time, from exactly one of ``fee`` and ``fee_at``.

    Args:
        fee: The fee of every fill, or None.
        fee_at: The fee of a fill at each time, or None.

    Returns:
        ``fee_at``, or ``fee`` at every time.

    Raises:
        TypeError: Both or neither are given.
    """
    if fee_at is not None and fee is None:
        return fee_at
    if fee is not None and fee_at is None:
        flat = fee
        return lambda _when: flat
    raise TypeError("give exactly one of fee and fee_at")


def fill(
    contract: Contract,
    side: str,
    after: datetime,
    budget: float,
    fee: Fee | None = None,
    limit: float | None = None,
    window: timedelta = FILL_WINDOW,
    *,
    fee_at: FeeAt | None = None,
) -> Fill:
    """Buy one side of a contract as a taker or as a maker, at the trades after a decision.

    Only trades after ``after``, within ``window`` and before the close (or an earlier UMA
    outcome proposal, #5146), can fill.
    With no ``limit``, the order is a taker's. A real taker's order fills at once, at the ask
    on the book. So it never gets a price from after a scheduled event of its series. Only
    trades before the first such event after ``after`` can fill it (:attr:`Contract.events`,
    #2852). Each trade in which a taker bought the same side fills at its price, up to its
    size, and pays the taker fee. With a ``limit``, the order is a maker's. Each trade in which
    a taker bought the other side can fill it. The trade's price for this side must be
    strictly below the limit. It fills at the limit, up to the
    trade's size, and pays the maker fee. The contract's ``haircut`` cuts each trade's size,
    because that share of a match reverts on-chain at Polymarket (#1752). The fills stop
    when the budget can't buy one more contract. Each fill pays the fee as one order: the fee
    that ``fee_at`` gives at the time of its trade, or ``fee`` when ``fee_at`` is None.

    Args:
        contract: The contract, with its trades.
        side: :data:`YES` or :data:`NO`.
        after: The time of the decision.
        budget: The money to spend before fees.
        fee: The fee of every fill. Give ``fee`` or ``fee_at``.
        limit: None for a taker, or the maker's price of one contract of ``side``.
        window: How long after ``after`` a trade can still fill the order.
        fee_at: The fee of a fill at each time, from :func:`venue_fee`.

    Returns:
        What it bought, with the time of its last fill. Nothing is bought when no trade fits.
    """
    maker = limit is not None
    at = _fee_at(fee, fee_at)
    quantity = cost = fees = 0.0
    last = None
    legs: list[tuple[datetime, float]] = []
    end = min(after + window, contract.trade_end())
    end = end if maker else contract.cut(after, end)
    for t in contract.trades:
        # A taker order matches a taker of the same side; a maker order, of the other side.
        if t.time <= after or t.yes_taker == ((side == YES) == maker):
            continue
        if t.time >= end:
            break
        price = t.side_price(side)
        if limit is not None:
            if price >= limit:
                continue
            price = limit
        if price <= 0:
            continue
        size = t.size * (1.0 - contract.haircut)  # the part of the match that doesn't revert
        take = min(size, math.floor((budget - (cost - fees)) / price))
        if take <= 0:
            break
        charge = at(t.time)(price, take, maker)
        leg_cost = price * take + charge
        quantity, cost, fees = quantity + take, cost + leg_cost, fees + charge
        last = t.time
        legs.append((t.time, leg_cost))
    return Fill(quantity, cost, fees, last, tuple(legs))


def sell(contract: Contract, side: str, quantity: float, after: datetime, end: datetime,
         fee: Fee | None = None, *, fee_at: FeeAt | None = None) -> Sale:  # fmt: skip
    """Sell one side of a contract as a taker, at the trades after ``after``.

    Each trade in which a taker bought the other side sold this side at its price. So it
    fills the sale at that price, up to its size, and pays the taker fee at the trade's time
    (:func:`fill`). Only trades after
    ``after`` and before ``end`` and the close can fill. A real taker's sale fills at once, at
    the bid on the book. So it never gets a price from after a scheduled event of its series.
    Only trades before the first such event after ``after`` can fill it (:meth:`Contract.cut`,
    #2856). The replay offers the rest again at its next step, after the event.

    Args:
        contract: The contract, with its trades.
        side: :data:`YES` or :data:`NO`, the side held.
        quantity: The contracts to sell.
        after: The time from which the sale can fill.
        end: The time at which the sale stops for now, if no event comes first.
        fee: The fee of every fill. Give ``fee`` or ``fee_at``.
        fee_at: The fee of a fill at each time, from :func:`venue_fee`.

    Returns:
        What it sold. Nothing is sold when no trade fits.
    """
    at = _fee_at(fee, fee_at)
    sold = proceeds = fees = 0.0
    legs: list[tuple[datetime, float]] = []
    end = contract.cut(after, min(end, contract.closes))
    for t in contract.trades[bisect.bisect_right(contract.times, after) :]:
        if t.yes_taker == (side == YES):
            continue
        if t.time >= end:
            break
        take = min(t.size, quantity - sold)
        if take <= 0:
            break
        price = t.side_price(side)
        charge = at(t.time)(price, take, False)
        sold, proceeds, fees = sold + take, proceeds + price * take - charge, fees + charge
        legs.append((t.time, take))
    return Sale(sold, proceeds, fees, tuple(legs))


def fill_events(
    legs: Sequence[tuple[datetime, float]], opening: bool
) -> list[tuple[datetime, float, int]]:
    """Convert buy fill legs into intraday ``(time, delta_dollars, delta_count)`` events (#3125).

    Args:
        legs: Each filled trade's ``(time, cost_with_fee)``.
        opening: True when this fill opens a new position rather than adding to an open one.

    Returns:
        Exposure timeline events for :func:`day_exposure`.
    """
    return [
        (t, leg_cost, 1 if opening and idx == 0 else 0) for idx, (t, leg_cost) in enumerate(legs)
    ]


def sale_events(
    legs: Sequence[tuple[datetime, float]], quantity: float, day_value: float, full: bool
) -> list[tuple[datetime, float, int]]:
    """Convert sale legs into intraday ``(time, delta_dollars, delta_count)`` events (#3125).

    Args:
        legs: Each sold trade's ``(time, quantity_sold)``.
        quantity: Position quantity before the sale.
        day_value: Position dollar basis before the sale.
        full: True when the sale closes the entire position.

    Returns:
        Exposure timeline events for :func:`day_exposure`.
    """
    last = len(legs) - 1
    return [
        (t, -day_value * (qty / quantity), -1 if full and idx == last else 0)
        for idx, (t, qty) in enumerate(legs)
    ]


def day_exposure(
    start: datetime,
    end: datetime,
    open_dollars: float,
    open_count: int,
    events: Sequence[tuple[datetime, float, int]],
    equity: float,
) -> tuple[float, float]:
    """Time-weighted gross exposure and wall-clock active share over one period (#3125).

    Sweeps ``events`` of ``(time, delta_dollars, delta_count)`` across ``[start, end]``.
    Gross exposure sums across simultaneous positions, while active time is the union of
    intervals in which at least one position is open.

    Args:
        start: Period start timestamp.
        end: Period end timestamp, after ``start``.
        open_dollars: Total marked value of positions already open at ``start``.
        open_count: Number of positions already open at ``start``.
        events: Intraday ``(time, delta_dollars, delta_count)`` changes.
        equity: Bankroll at ``start`` used as the exposure denominator.

    Returns:
        ``(exposure, active)``: mean gross exposure over ``[start, end]``, and the share of
        ``[start, end]`` with an open position.
    """
    span = (end - start).total_seconds()
    if span <= 0:
        return 0.0, 0.0
    cursor = start
    level, count = open_dollars, open_count
    dollar_secs = active_secs = 0.0
    # Process opens before closes at identical timestamps so transient zero-counts don't zero level.
    for when, delta_dollars, delta_count in sorted(events, key=lambda e: (e[0], -e[2])):
        t = min(end, max(start, when))
        if count > 0:
            dt = (t - cursor).total_seconds()
            dollar_secs += level * dt
            active_secs += dt
        count += delta_count
        level = 0.0 if count <= 0 else max(0.0, level + delta_dollars)
        cursor = t
    if count > 0:
        tail = (end - cursor).total_seconds()
        dollar_secs += level * tail
        active_secs += tail
    exposure = dollar_secs / (span * equity) if equity > 0 else 0.0
    return exposure, active_secs / span


@dataclass
class _Position:
    """An open position.

    Attributes:
        contract: The contract.
        side: The side held.
        quantity: The contracts held.
        cost: Their cost, with the fees.
        exit: None while it is held to settlement. Else the time from which it is sold.
        day_value: Position dollar basis for the current day's exposure sweep (#3125).
    """

    contract: Contract
    side: str
    quantity: float
    cost: float
    exit: datetime | None = None
    day_value: float = 0.0

    def mark(self, at: datetime) -> float:
        """The position's value at its side's last traded price, or its cost with no trade.

        Args:
            at: The time.

        Returns:
            The value in currency.
        """
        last = self.contract.last(at)
        return self.quantity * last.side_price(self.side) if last else self.cost

    def paid(self) -> float:
        """What the position pays at settlement.

        Returns:
            The payout in currency.
        """
        payout = self.contract.payout or 0.0
        return self.quantity * (payout if self.side == YES else 1.0 - payout)


def _add(held: dict[str, _Position], order: Order, contract: Contract, got: Fill,
         when: datetime) -> None:  # fmt: skip
    """Add a fill to the position of the order's market, or open the position.

    With ``hold``, the exit moves to ``hold`` days after the newest fill. An exit that has
    started by ``when``, such as from a :class:`Sell`, stays.

    Args:
        held: The open positions by market. Changed in place.
        order: The order that filled.
        contract: Its contract.
        got: The fill, with at least one contract.
        when: The time of the step.
    """
    exit_ = None
    if order.hold is not None and got.last is not None:
        exit_ = got.last + timedelta(days=order.hold)
    p = held.get(order.market)
    if p is None:
        held[order.market] = _Position(contract, order.side, got.quantity, got.cost, exit_)
        return
    p.quantity, p.cost = p.quantity + got.quantity, p.cost + got.cost
    if exit_ is not None and (p.exit is None or p.exit > when):
        p.exit = exit_
