"""Bet on one Kalshi payrolls market a report when stocks and the 2-year yield agree.

This revises :mod:`kalshi_payrolls_stock_month` (draw-1227170612). It reads two series from
``params["signals"]``, as known at each decision. They are the closes of the SPDR S&P 500 ETF
(Yahoo Finance's ``SPY``) and the 2-year Treasury yield (FRED's ``DGS2``). It takes the change
of each over ``lookback`` days. When both rose by their least move or more, the side is yes.
When both fell by it or more, the side is no. Otherwise the rule buys nothing. It keeps the
markets that close within ``days_to_close`` days, whose side last traded from ``low`` to
``high``. Of those, it buys only the one of each report whose side's price is nearest 50c. The
order spends ``stake`` of the bankroll as a taker. The part that is not filled stays in force
until the market closes. The rule orders each report once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import SIGNAL as STOCKS
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_stock_selloff import log_change
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims_agree import MIDDLE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_small_cap_lead import MOVE as STOCK_MOVE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import (
    DAYS_TO_CLOSE,
    LOOKBACK,
)
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import MOVE as YIELD_MOVE
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import SIGNAL as YIELD
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change, side_of


def agreed_side(params: Mapping[str, Any]) -> str | None:
    """The side that the moves of stocks and of the 2-year yield both favour.

    Args:
        params: ``lookback``, ``stock_move`` and ``yield_move``, with the bars of both series
            in ``params["signals"]``, by :data:`STOCKS` and :data:`YIELD`.

    Returns:
        Yes when both rose by their least move or more, no when both fell by it or more, else
        None. It is None too when either change is unknown.
    """
    signals = params.get(SIGNALS, {})
    days = float(params.get("lookback", LOOKBACK))
    stocks = side_of(log_change(signals.get(STOCKS), days),
                     float(params.get("stock_move", STOCK_MOVE)))  # fmt: skip
    yields = side_of(change(signals.get(YIELD), days), float(params.get("yield_move", YIELD_MOVE)))
    return stocks if stocks == yields else None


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
        params: ``days_to_close``, ``low``, ``high`` and ``stake``, with those that
            :func:`agreed_side` reads.
        state: The survey months already ordered, or None at the start.

    Returns:
        ``(orders, state)``, with at most one order for each survey month.
    """
    done: frozenset[tuple[int, int]] = state or frozenset()
    chosen = agreed_side(params)
    if chosen is None:
        return [], done
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    found: dict[tuple[int, int], list[tuple[tuple[float, str], Order]]] = {}
    for c in open_:
        month = reference_month(c.market)
        if not c.trades or month is None or month in done or c.closes - at > window:
            continue
        price = c.trades[-1].side_price(chosen)
        if low <= price <= high:
            # The markets of one report win or lose together, so the report gets one bet only:
            # the market nearest 50c, with the market's id to break a tie.
            rank = (abs(price - MIDDLE), c.market)
            order = Order(c.market, chosen, stake, until=c.closes)
            found.setdefault(month, []).append((rank, order))
    orders = [min(ranked)[1] for ranked in found.values()]
    return orders, done | found.keys()
