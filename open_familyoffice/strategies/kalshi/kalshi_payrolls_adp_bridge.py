"""Buy the side of Kalshi's payrolls markets that ADP's private payrolls favour.

Each Kalshi payrolls market asks whether nonfarm payrolls rose by more than a threshold in one
month. ADP publishes its count of private payrolls (FRED's ``ADPMNUSNERSA``) on the Wednesday before
the BLS report. At each decision, the rule reads that count and nonfarm payrolls (FRED's
``PAYEMS``), both as known then (``params["signals"]``, from the spec's ``datasets``). It trades a
market only while ADP's value for the market's month is known and PAYEMS's isn't. A month's gap is
PAYEMS's change less ADP's. The forecast is ADP's change in the market's month plus the mean gap of
the last ``months`` months in which both are known. The gaps' sample standard deviation is the
forecast's spread. The rule reads each market that closes within ``days_to_close`` days and last
traded within ``fresh`` days. It buys the side whose chance from the forecast is above its price by
``gap`` or more, when that price is from ``low`` to ``high``. Each order spends ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout. The
replay buys a market at most once.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from statistics import NormalDist
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_fed_employment_premium import SIGNAL as PAYROLLS
from open_familyoffice.strategies.kalshi.kalshi_payrolls_base_rate import GAP, JOBS
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import HIGH, LOW, STAKE
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import threshold
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import DIGITS, FRESH
from open_familyoffice.units import Source

ADP = Source("fred", "ADPMNUSNERSA")  # ADP's private payrolls, in jobs, as the spec names it
DAYS_TO_CLOSE = 7  # trade only markets that close within this many days
MONTHS = 24  # the months of the gap between PAYEMS's and ADP's changes


def changes(bars: Sequence[Bar], scale: float) -> dict[tuple[int, int], float]:
    """The monthly changes of a monthly series, by month.

    Args:
        bars: The series' bars as known at the decision, in time order, each dated on the
            first day of its month.
        scale: The jobs in one unit of the series.

    Returns:
        Each month's change from the bar before it, in jobs, as ``{(year, month): change}``.
        A month whose bar before it isn't the month before has no change.
    """
    found = {}
    for old, new in pairwise(bars):
        before, month = _month(old), _month(new)
        if before == _previous(month):
            found[month] = scale * (new.values["value"] - old.values["value"])
    return found


def _month(bar: Bar) -> tuple[int, int]:
    """The month of a monthly bar.

    Args:
        bar: The bar, dated on the first day of its month.

    Returns:
        ``(year, month)``.
    """
    return int(bar.time[:4]), int(bar.time[5:7])


def _previous(month: tuple[int, int]) -> tuple[int, int]:
    """The month before a month.

    Args:
        month: The month, as ``(year, month)``.

    Returns:
        The month before it, as ``(year, month)``.
    """
    year, number = month
    return (year, number - 1) if number > 1 else (year - 1, 12)


def forecast(adp: Sequence[Bar], payrolls: Sequence[Bar], month: tuple[int, int],
             months: int) -> NormalDist | None:  # fmt: skip
    """The distribution of the change of payrolls in a month, from ADP's change.

    Args:
        adp: ADP's bars as known at the decision, in time order, in jobs.
        payrolls: PAYEMS's bars as known at the decision, in time order, in thousands.
        month: The month of the report, as ``(year, month)``.
        months: The months of the gap to read, at least 2.

    Returns:
        A normal distribution, in jobs, whose mean is ADP's change in ``month`` plus the gap's
        mean, and whose standard deviation is the gap's. None when ADP's change in ``month``
        isn't known, when PAYEMS's value for ``month`` is known, or when fewer than ``months``
        earlier months have both changes.
    """
    private, total = changes(adp, 1.0), changes(payrolls, JOBS)
    if month not in private or any(_month(b) == month for b in payrolls):
        return None
    both = sorted(m for m in private.keys() & total.keys() if m < month)[-months:]
    if len(both) < months:
        return None
    gaps = NormalDist.from_samples([total[m] - private[m] for m in both])
    return NormalDist(private[month] + gaps.mean, gaps.stdev)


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
        params: ``days_to_close``, ``fresh``, ``months``, ``gap``, ``low``, ``high`` and
            ``stake``, with ADP's and PAYEMS's bars in ``params["signals"]``, by :data:`ADP`
            and by ``PAYROLLS``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. A market has none when its month has no forecast.
    """
    signals = params.get(SIGNALS, {})
    adp, payrolls = signals.get(ADP, ()), signals.get(PAYROLLS, ())
    months = int(params.get("months", MONTHS))
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    fresh = timedelta(days=float(params.get("fresh", FRESH)))
    gap, stake = float(params.get("gap", GAP)), float(params.get("stake", STAKE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    orders = []
    for c in open_:
        level, month = threshold(c.market), reference_month(c.market)
        if not c.trades or level is None or month is None or c.closes - at > window:
            continue
        # An old price can trail ADP's report, so its gap isn't real.
        last = c.trades[-1]
        if at - last.time > fresh:
            continue
        jobs = forecast(adp, payrolls, month, months)
        if jobs is None:
            continue
        # The two gaps have opposite signs, so at most one side is bought.
        yes = 1.0 - jobs.cdf(level)
        for side, chance in ((YES, yes), (NO, 1.0 - yes)):
            price = last.side_price(side)
            if round(chance - price, DIGITS) >= gap and low <= price <= high:
                orders.append(Order(c.market, side, stake))
    return orders, state
