"""How a contract order buys and how a position sells, at the trades after a decision.

There is no historical order book of Kalshi's or Polymarket's contracts, so the trades are
the only evidence of a price. :func:`fill` buys at later trades, as a taker or as a maker.
:func:`sell` sells at later trades as a taker. :mod:`event_replay` calls both (#1496).
"""

from __future__ import annotations

import bisect
import math
from dataclasses import dataclass
from datetime import datetime, timedelta

from open_familyoffice.costs import ALWAYS, VENUES, Fee
from open_familyoffice.event_contracts import YES, Contract, Order

FILL_WINDOW = timedelta(days=1)  # how long after a daily decision an order can still fill


@dataclass(frozen=True)
class Fill:
    """What an order bought.

    Attributes:
        quantity: The contracts bought.
        cost: The money paid, with the fees.
        fees: The fees in it.
    """

    quantity: float
    cost: float
    fees: float
    last: datetime | None = None


@dataclass(frozen=True)
class Sale:
    """What a sale sold.

    Attributes:
        quantity: The contracts sold.
        proceeds: The money received, less the fees.
        fees: The fees in it.
    """

    quantity: float
    proceeds: float
    fees: float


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


def venue_fee(contract: Contract, fee: Fee | None) -> tuple[Fee, datetime]:
    """The fee on a contract's fills, and the time from which its fills pay it (#2507).

    Args:
        contract: The contract.
        fee: The run's fee for every fill, or None for the fee of the contract's venue.

    Returns:
        ``fee`` from :data:`~open_familyoffice.costs.ALWAYS` when it is given. Otherwise the
        venue's fee, from the time that the venue's start date gives this contract.
    """
    if fee is not None:
        return fee, ALWAYS
    model = VENUES[contract.venue]
    return model.fee, model.charged_from(contract.opened)


def fill(
    contract: Contract,
    side: str,
    after: datetime,
    budget: float,
    fee: Fee,
    limit: float | None = None,
    window: timedelta = FILL_WINDOW,
    *,
    charged_from: datetime = ALWAYS,
) -> Fill:
    """Buy one side of a contract as a taker or as a maker, at the trades after a decision.

    Only trades after ``after``, within ``window`` and before the close, can fill.
    With no ``limit``, the order is a taker's. A real taker's order fills at once, at the ask
    on the book. So it never gets a price from after a scheduled event of its series. Only
    trades before the first such event after ``after`` can fill it (:attr:`Contract.events`,
    #2852). Each trade in which a taker bought the same side fills at its price, up to its
    size, and pays the taker fee. With a ``limit``, the order is a maker's. Each trade in which
    a taker bought the other side can fill it. The trade's price for this side must be
    strictly below the limit. It fills at the limit, up to the
    trade's size, and pays the maker fee. The contract's ``haircut`` cuts each trade's size,
    because that share of a match reverts on-chain at Polymarket (#1752). The fills stop
    when the budget can't buy one more contract. Each fill pays the fee as one order, if its
    trade is at or after ``charged_from``.

    Args:
        contract: The contract, with its trades.
        side: :data:`YES` or :data:`NO`.
        after: The time of the decision.
        budget: The money to spend before fees.
        fee: The venue's fee.
        limit: None for a taker, or the maker's price of one contract of ``side``.
        window: How long after ``after`` a trade can still fill the order.
        charged_from: The time from which a fill pays ``fee``, from
            :meth:`~open_familyoffice.costs.CostModel.charged_from`. Earlier fills pay none.

    Returns:
        What it bought, with the time of its last fill. Nothing is bought when no trade fits.
    """
    maker = limit is not None
    quantity = cost = fees = 0.0
    last = None
    end = min(after + window, contract.closes)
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
        charge = fee(price, take, maker) if t.time >= charged_from else 0.0
        quantity, cost, fees = quantity + take, cost + price * take + charge, fees + charge
        last = t.time
    return Fill(quantity, cost, fees, last)


def sell(contract: Contract, side: str, quantity: float, after: datetime, end: datetime,
         fee: Fee, *, charged_from: datetime = ALWAYS) -> Sale:  # fmt: skip
    """Sell one side of a contract as a taker, at the trades after ``after``.

    Each trade in which a taker bought the other side sold this side at its price. So it
    fills the sale at that price, up to its size, and pays the taker fee if the trade is at or
    after ``charged_from``. Only trades after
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
        fee: The venue's fee.
        charged_from: The time from which a fill pays ``fee``. Earlier fills pay none.

    Returns:
        What it sold. Nothing is sold when no trade fits.
    """
    sold = proceeds = fees = 0.0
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
        charge = fee(price, take, False) if t.time >= charged_from else 0.0
        sold, proceeds, fees = sold + take, proceeds + price * take - charge, fees + charge
    return Sale(sold, proceeds, fees)
