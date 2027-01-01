"""Bet on one lagging Kalshi payrolls market a report after a month's move in the S&P 500.

This revises :mod:`kalshi_payrolls_stock_month` (draw-1231233525). Each day, it reads the closes
of the SPDR S&P 500 ETF (Yahoo Finance's ``SPY``) from ``params["signals"]``, as known then. It
takes the log change over ``lookback`` days. When the fund rose by ``move`` or more, the side is
yes. When it fell by ``move`` or more, the side is no. Otherwise the rule buys nothing. It keeps
markets that close within ``days_to_close`` days and traded by ``price_lookback`` days earlier.
It keeps only markets whose favoured side did not rise over those ``price_lookback`` days, and
whose last price is from ``low`` to ``high``. Of those, it buys one market a report: the one
whose side's last price is nearest 50c. Each order spends ``stake`` of the bankroll as a taker.
The unfilled part stays in force until close. The rule orders each report once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import SIGNAL, log_change
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims_agree import MIDDLE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_small_cap_lead import MOVE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import (
    DAYS_TO_CLOSE,
    LOOKBACK,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of

PRICE_LOOKBACK = DAYS_TO_CLOSE  # days over which the contract's own price must not have risen


def lagging_price(
    contract: Contract,
    at: datetime,
    side: str,
    lookback: timedelta,
) -> float | None:
    """The side's last price when it has not risen over ``lookback``.

    Args:
        contract: The open contract, with its trades up to ``at``.
        at: The time of the decision, in UTC.
        side: The favoured side, yes or no.
        lookback: The span over which the side's price must not have risen.

    Returns:
        The side's last price at ``at``, or None when no earlier trade exists or the price rose.
    """
    if not contract.trades:
        return None
    earlier = contract.last(at - lookback)
    if earlier is None:
        return None
    price = contract.trades[-1].side_price(side)
    return price if price <= earlier.side_price(side) else None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``lookback``, ``move``, ``price_lookback``, ``low``, ``high``
            and ``stake``, with the fund's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: The survey months already ordered, or None at the start.

    Returns:
        ``(orders, state)``, with at most one order for each survey month.
    """
    done: frozenset[tuple[int, int]] = state or frozenset()
    moved = log_change(
        params.get(SIGNALS, {}).get(SIGNAL),
        float(params.get("lookback", LOOKBACK)),
    )
    chosen = side_of(moved, float(params.get("move", MOVE)))
    if chosen is None:
        return [], done
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    price_window = timedelta(days=float(params.get("price_lookback", PRICE_LOOKBACK)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    found: dict[tuple[int, int], list[tuple[tuple[float, str], Order]]] = {}
    for c in open_:
        month = reference_month(c.market)
        if month is None or month in done or c.closes - at > window:
            continue
        price = lagging_price(c, at, chosen, price_window)
        if price is not None and low <= price <= high:
            # The markets of one report win or lose together, so the report gets one bet only:
            # the lagging market nearest 50c, with the market's id to break a tie.
            rank = (abs(price - MIDDLE), c.market)
            order = Order(c.market, chosen, stake, until=c.closes)
            found.setdefault(month, []).append((rank, order))
    orders = [min(ranked)[1] for ranked in found.values()]
    return orders, done | found.keys()
