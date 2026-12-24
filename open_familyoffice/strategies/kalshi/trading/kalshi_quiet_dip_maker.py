"""Bid as a maker for a favourite Kalshi Fed, CPI or payrolls side at its five-day low.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_quiet_dip_buy` (draw-1208034031), in
the ``kalshi-hourly-dip-buy`` family. That unit bought any side from 15c to 85c as a taker
within one hour and held it to payout. This rule keeps the quiet window between releases and
the hold to settlement, and buys only favourites (``low`` to ``high``). It rests a maker bid
at the side's last traded price rounded to the cent for ``rest`` hours, stopping ``min_days``
days before close.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as parent

MIN_DAYS = 7  # do not buy or rest bids inside a market's final week
LOW = 0.50  # buy only the favourite side, at 50c and over
STAKE = 0.05  # share of the bankroll per market
REST = 24  # hours that a maker bid stays on the book


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The resting maker bids for one hour.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days``, ``rest``, and the parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_dip_buy.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: maker bids for qualifying favourite dips closing strictly more
        than ``min_days`` days after ``at``, resting until ``min(at + rest, closes - min_days)``.
    """
    near = timedelta(days=float(params.get("min_days", MIN_DAYS)))
    rest = timedelta(hours=float(params.get("rest", REST)))
    eligible = [c for c in open_ if c.closes - at > near]
    merged = {"low": LOW, "stake": STAKE, **params}
    orders, state = parent.step(at, eligible, merged, state)
    by_id = {c.market: c for c in eligible}
    return [
        replace(
            o,
            limit=round(by_id[o.market].trades[-1].side_price(o.side), 2),
            until=min(at + rest, by_id[o.market].closes - near),
        )
        for o in orders
    ], state
