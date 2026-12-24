"""Buy the side of Kalshi's next CPI and payrolls markets that the last surprise favours.

Draw-1224021638. Each market asks whether one month's print is above a threshold. The signal
is the last release's surprise: the print less the median that Kalshi's prices implied before
the release (``release-forecasts``). The rule reads it as known at each decision, in
``params["signals"]``, from the spec's ``datasets``. After a surprise of the series' least size
or more, the side is yes. After a miss of that size or more, the side is no. Otherwise the rule
buys nothing. A surprise older than ``max_age`` days doesn't count. The rule buys the side in
each market that closes within ``days_to_close`` days, when that side's last traded price is
from ``low`` to ``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.data.macro import release_forecasts
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of
from open_familyoffice.units import Source

DAYS_TO_CLOSE = 28  # the time from one release to the next
MAX_AGE = 40  # the oldest surprise that counts, in days
# Each release's parameter for the least surprise that counts, and its default. CPI's is one
# step of its print, in percentage points. Payrolls' is in jobs.
LEAST = {"cpi": ("cpi_surprise", 0.1), "payrolls": ("payrolls_surprise", 25000.0)}
# Each Kalshi series' release, such as KXCPI's "cpi".
RELEASES = {release_forecasts.FAMILIES[name][0]: name for name in LEAST}


def signal(release: str) -> Source:
    """The series of a release's surprises.

    Args:
        release: The release, a key of :data:`LEAST`.

    Returns:
        Its series in ``release-forecasts``.
    """
    return Source(release_forecasts.DATASET, f"{release}.{release_forecasts.SURPRISE}")


def last_surprise(bars: Sequence[Bar] | None, at: datetime, max_age: float) -> float | None:
    """The newest surprise, when it is not too old.

    Args:
        bars: The release's surprises known at ``at``, in time order, or None for no signal.
        at: The time of the decision.
        max_age: The oldest surprise that counts, in days.

    Returns:
        The surprise, or None when there is none, or when the newest is older than ``max_age``.
    """
    if not bars or at - datetime.fromisoformat(bars[-1].time) > timedelta(days=max_age):
        return None
    return bars[-1].values[release_forecasts.SURPRISE]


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
        params: ``days_to_close``, ``max_age``, ``cpi_surprise``, ``payrolls_surprise``,
            ``low``, ``high`` and ``stake``, with the surprises' bars in ``params["signals"]``,
            by :func:`signal`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A series whose last surprise is unknown, old or small has none.
    """
    signals = params.get(SIGNALS, {})
    max_age = float(params.get("max_age", MAX_AGE))
    sides = {}
    for series, release in RELEASES.items():
        name, least = LEAST[release]
        found = last_surprise(signals.get(signal(release)), at, max_age)
        sides[series] = side_of(found, float(params.get(name, least)))
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        chosen = sides[c.series]
        if chosen is None or not c.trades or c.closes - at > window:
            continue
        if low <= c.trades[-1].side_price(chosen) <= high:
            orders.append(Order(c.market, chosen, stake))
    return orders, state
