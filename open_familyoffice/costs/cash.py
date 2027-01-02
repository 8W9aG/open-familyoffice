"""The risk-free rate: what idle cash earns in a backtest, and the Sharpe ratio over it (#461).

The rate is FRED's three-month Treasury bill rate (:data:`RISK_FREE`, DTB3). Each period
reads the rate known at its start (:func:`known_rates`), by the rule of every FRED series
(:mod:`vintages`, #1130). In
:func:`harness.simulate`, a share of capital not in any ticker earns it. So a strategy that
is often out of the market is not understated. The record reports the Sharpe ratio on
returns less the bill return, beside the raw one. The verdict still judges raw returns. A
change there is the maintainer's decision, with a ``PROTOCOL_VERSION`` bump.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime
from itertools import pairwise
from typing import Any

from open_familyoffice.costs.costs import CostModel
from open_familyoffice.evaluation.evaluation import WARNING, Check, Estimate
from open_familyoffice.evaluation.stats.metrics import max_drawdown, sharpe
from open_familyoffice.store.store import public
from open_familyoffice.store.vintages import estimated
from open_familyoffice.units import Source

RISK_FREE = Source("fred", "DTB3")  # the three-month bill rate, in percent a year
BASIS = 360  # DTB3 is on a discount basis: a year of 360 days
TOLERANCE = 1e-12  # excess returns closer than this a period are equal: float error only


def known_rates(
    records: Sequence[dict[str, Any]], times: Sequence[datetime], dataset: str = RISK_FREE.dataset
) -> dict[datetime, float]:
    """Each period's rate as known at its start, keyed by its end, in the series' unit.

    The rate is the value of the latest date on or before the start, as that value was public
    at the start (:func:`store.public`). The series is swept once, in order of when each line
    became public, so a revision counts only from then. The lines are
    :func:`vintages.estimated`'s: a FRED value from before the series' first vintage counts
    from its estimated first release (#1102, #1130). The bill rate (:func:`bill_returns`) and
    each currency pair's two short rates (:mod:`fxcarry`, #1081) are read by this one rule.

    Args:
        records: A rate series' stored lines (``Store.records``), or none.
        times: The run's times, in order.
        dataset: The series' dataset, which decides whether its lines are estimated. The
            bill rate's (FRED) by default.

    Returns:
        The rate of each period that has a known rate, by the period's end.
    """
    shown = estimated(records, dataset)
    lines = sorted(((public(r), r) for r in shown if "value" in r["values"]), key=lambda p: p[0])
    latest: dict[datetime, float] = {}
    top: datetime | None = None  # the latest date of any public line
    rates, i = {}, 0
    for start, end in pairwise(times):
        while i < len(lines) and lines[i][0] <= start.timestamp():
            time = datetime.fromisoformat(lines[i][1]["time"])
            latest[time] = lines[i][1]["values"]["value"]
            if top is None or time > top:  # pragma: no mutate, equivalent: a tie keeps the date
                top = time
            i += 1
        newest = top
        # A value public before its own date. At top == start, both ways give top.
        if top is not None and top > start:  # pragma: no mutate, equivalent: see above
            newest = max((t for t in latest if t <= start), default=None)
        if newest is not None:
            rates[end] = latest[newest]
    return rates


def days(start: datetime, end: datetime) -> float:
    """A period's length in days, which a rate a year accrues over.

    Args:
        start: The period's start.
        end: The period's end.

    Returns:
        The days, with any part of a day.
    """
    return (end - start).total_seconds() / 86_400


def bill_returns(
    records: Sequence[dict[str, Any]], times: Sequence[datetime]
) -> dict[datetime, float]:
    """Each period's bill return, at the rate known at its start, keyed by its end.

    A period of d days earns rate / 100 × d / 360. Before the first rate is known, a period
    earns nothing. The rate is :func:`known_rates`'.

    Args:
        records: DTB3's stored lines (``Store.records``), or none.
        times: The run's times, in order.

    Returns:
        The return of each period that has a known rate, by the period's end.
    """
    rates = known_rates(records, times)
    return {end: rates[end] / 100 * days(start, end) / BASIS
            for start, end in pairwise(times) if end in rates}  # fmt: skip


def excess(returns: Sequence[float], bills: Sequence[float]) -> list[float]:
    """The returns less each period's bill return.

    Args:
        returns: The run's returns.
        bills: The bill return of each period, on the same times, or none for a run that
            earned nothing on cash.

    Returns:
        The excess returns, the returns themselves with no bills. ``zip`` raises ValueError
        when there are bills, but not one for each return.

    Examples:
        >>> excess([0.03, 0.01], [0.01, 0.01]), excess([0.02], [])
        ([0.019999999999999997, 0.0], [0.02])
    """
    return [r - b for r, b in zip(returns, bills or [0.0] * len(returns), strict=True)]


def excess_sharpe(returns: Sequence[float], bills: Sequence[float]) -> Estimate:
    """The Sharpe ratio of the returns less each period's bill return.

    Args:
        returns: The run's returns.
        bills: The bill return of each period, on the same times, or none for a run that
            earned nothing on cash.

    Returns:
        The estimate, 0 when the excess returns are all equal within :data:`TOLERANCE`.
        With fewer than 2 returns, ``metrics.sharpe`` raises ValueError.
    """
    over = excess(returns, bills)
    if len(over) >= 2 and max(over) - min(over) < TOLERANCE:
        return Estimate(0.0)
    return sharpe(over)


def gaps(rates: Mapping[datetime, float], ends: Sequence[datetime]) -> tuple[int, int]:
    """The periods with no known bill rate, before the first known one and after it (#1190).

    Args:
        rates: Each period's bill return with a known rate, by its end (``Market.cash``).
        ends: The run's period ends.

    Returns:
        The leading periods, before the first with a rate, then the gaps after it. Both are
        0 when no period has a rate, which :func:`check` reports on its own.
    """
    known = [end in rates for end in ends]
    if not any(known):
        return 0, 0
    first = known.index(True)
    return first, known[first:].count(False)


def check(bills: Sequence[float], missing: tuple[int, int] = (0, 0)) -> Check:
    """Whether idle cash earned the bill rate. It doesn't change the verdict.

    Args:
        bills: The run's bill returns (``Run.bills``), none when no rate was known.
        missing: The periods with no known rate, before the first known one and after it
            (:func:`gaps`, ``Run.bill_gaps``).

    Returns:
        The check. It fails when no period had a rate, or when a period after the first
        known rate has none, which earns nothing. Periods before the first rate pass, with
        their count: the rate's series starts later than the run.
    """
    leading, interior = missing
    if not bills:
        reason = "idle cash earns nothing, because DTB3 isn't in the store"
    elif interior:
        reason = (f"idle cash earns DTB3, but {interior} period(s) after its first known rate "
                  "have none, and earn nothing")  # fmt: skip
    else:
        reason = "idle cash earns FRED's three-month bill rate (DTB3)" + (
            f", from its first known rate: the first {leading} period(s) earn nothing"
            if leading else "")  # fmt: skip
    return Check("risk-free rate", bool(bills) and not interior, f"{WARNING} (#461): {reason}")


def interest(funded: Mapping[str, float], owed: float, rate: float) -> float:
    """What the bill rate adds to one period's return, as a share of capital (#5183).

    Only the account's own cash earns interest: 1 less the long weights. The cash from a short
    sale earns none. The broker pays interest on it only to an account of more than USD 100,000,
    and not on the first USD 100,000 of that cash. We judge each run on USD 100,000. The source
    is https://www.interactivebrokers.co.uk/en/accounts/fees/interestPaid_Example2.php, as a
    search extract gave it on 2027-01-02. Weights that sum above 1 borrow the rest at the rate.

    Args:
        funded: The weights that post capital, short ones below 0.
        owed: The dividends gone ex and not yet paid, as a share of capital. They earn nothing.
        rate: The period's bill return.

    Returns:
        The interest earned, or below 0 the interest paid.
    """
    net = 1 - sum(funded.values()) - owed
    own = 1 - sum(max(w, 0.0) for w in funded.values()) - owed
    return rate * (net if net < 0 else max(own, 0.0))


def financing(target: Mapping[str, float], length: float, model: CostModel,
              borrow: Mapping[str, float] | None = None) -> float:  # fmt: skip
    """One period's cost of financing the weights, as a share of capital (#554).

    Borrowed cash is the share by which the weights sum above 1. It pays the bill rate in
    :func:`harness.simulate`, and here the venue's margin spread on top. Each short position
    pays its ticker's own borrow fee on its value, or else the venue's (#4585). Both go through
    ``CostModel.carry``.

    Args:
        target: The weights held over the period, short ones below 0.
        length: The period's length, in days.
        model: The venue's cost model.
        borrow: The yearly fee of each ticker that has its own, or None.

    Returns:
        The cost, as a share of capital at the period's start.
    """
    borrowed = max(sum(target.values()) - 1.0, 0.0)
    own = borrow or {}
    shorts = sum(max(-w, 0.0) for t, w in target.items() if t not in own)
    cost = model.carry(borrowed, length, model.margin_spread) + model.carry(
        shorts, length, model.borrow_fee
    )
    return cost + sum(
        model.carry(max(-w, 0.0), length, own[t]) for t, w in target.items() if t in own
    )


def vol_targeted(
    returns: Sequence[float], benchmark: Sequence[float], bills: Sequence[float]
) -> tuple[float, list[float]] | None:
    """The returns scaled down to the benchmark's volatility, with the rest in bills (#3118).

    This follows ``sizing.target_volatility``: unlevered, scale-down only, and the capital
    that is scaled out earns the bill rate. Each period returns ``b + k·(r − b)``. The
    scale ``k`` is the smaller of 1 and the benchmark's standard deviation over the bills
    over the run's. A scale under 1 doesn't change the Sharpe ratio over the bills.

    Args:
        returns: The run's returns.
        benchmark: The benchmark's returns, on the same times.
        bills: The bill return of each period, on the same times, or none.

    Returns:
        The scale and the scaled returns. None when either excess over the bills doesn't
        vary, such as with a ``cash`` benchmark: then there is no volatility to target.

    Examples:
        >>> vol_targeted([0.2, -0.2], [0.1, -0.1], [])
        (0.5, [0.1, -0.1])
        >>> vol_targeted([0.2, -0.2], [0.01, 0.01], [0.01, 0.01]) is None
        True
    """
    ours, theirs = excess(returns, bills), excess(benchmark, bills)
    spread, target = statistics.pstdev(ours), statistics.pstdev(theirs)
    # A spread of exactly TOLERANCE is float error either way, so a mutant of < is equivalent.
    if spread < TOLERANCE or target < TOLERANCE:  # pragma: no mutate
        return None
    k = min(1.0, target / spread)
    # ours comes from returns, so the lengths are equal and a mutant of strict is equivalent.
    return k, [r - x + k * x for r, x in zip(returns, ours, strict=True)]  # pragma: no mutate


def drawdown_check(
    returns: Sequence[float], benchmark: Sequence[float], bills: Sequence[float], cap: float
) -> Check:
    """Whether the run's maximum drawdown is at or under ``cap`` (#3118).

    A run over the cap passes when it is at or under it once vol-targeted to the
    benchmark's volatility (:func:`vol_targeted`).

    Args:
        returns: The judged returns, after costs.
        benchmark: The benchmark's returns, on the same times.
        bills: The bill return of each period, on the same times, or none.
        cap: The largest drawdown that passes, as a share of the peak.

    Returns:
        The check, with the drawdown, the cap and, over the cap, the scale and the scaled
        drawdown.
    """
    raw = max_drawdown(returns)
    reason = f"its maximum drawdown is {raw:.1%}, " + ("at or under" if raw <= cap else "over")
    reason += f" the cap of {cap:.0%}"
    if raw <= cap:
        return Check("maximum drawdown", True, reason + " (#3118)")
    scaled = vol_targeted(returns, benchmark, bills)
    if scaled is None:
        return Check("maximum drawdown", False, reason + ", and the benchmark's excess over the "
                     "bills doesn't vary, so there is no volatility to target (#3118)")  # fmt: skip
    k, rows = scaled
    worst = max_drawdown(rows)
    reason += (f"; at {k:.2f} times its exposure, vol-targeted to the benchmark's volatility, "
               f"it is {worst:.1%} (#3118)")  # fmt: skip
    return Check("maximum drawdown", worst <= cap, reason)
