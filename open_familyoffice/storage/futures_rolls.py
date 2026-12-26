"""A provider's continuous futures series, back-adjusted at each roll by a stated rule (#2836).

Yahoo's continuous futures put one contract after the next with no adjustment. So the first
bar after each contract's last trading day opens on the next contract. The gap from the last
close to that open is the difference between two contract months, which no holder earned.
A future's ``contract.last_trading_day`` (:class:`contracts.LastDay`) states that day.
:func:`adjusted` scales every bar before each roll by the roll bar's open over the last close,
so that the gap goes away. The roll bar keeps its move from open to close. Scaling by a ratio,
not by a difference, keeps every price above 0 and keeps a ratio of two futures meaningful.

The adjustment is on the stored lines, as Yahoo's split adjustment is. So the newest bar is
the contract's own price. An older bar carries each later roll, as a split-adjusted close
carries each later split. ``scripts/hog_corn_rolls.py`` made the same adjustment for the paper
on ``hog-corn-ratio-low`` (#2820).
"""

from __future__ import annotations

import bisect
import calendar
import math
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from typing import Any

from open_familyoffice.costs.contracts import MONTH_CODES, ORDINALS, WEEKDAYS, Contract, LastDay

# A bar's stamp plus this falls on its session's date. A CME session opens at 17:00 Chicago
# time (22:00 or 23:00 UTC) on the evening before its date. A daily bar is stamped 04:00 or
# 05:00 UTC.
SESSION = timedelta(hours=2)
PRICES = ("Open", "High", "Low", "Close", "Adj Close")  # the fields that a roll scales
OHLC = ("Open", "High", "Low", "Close")  # the fields checked against the session's daily bar
HOURLY_RANGE_TOL = 0.03  # max log distance outside a session's daily [Low, High] (#4350)
HOURLY_FLAT_TOL = 0.05  # max log distance from a flat (Low == High) daily bar (#4350)


def session_date(time: datetime) -> date:
    """The date of the session that a bar belongs to, daily or hourly.

    Args:
        time: The bar's stamp, in UTC.

    Returns:
        The stamp's date after :data:`SESSION`.

    Examples:
        >>> from datetime import UTC
        >>> session_date(datetime(2024, 3, 3, 23, tzinfo=UTC)), session_date(
        ...     datetime(2024, 3, 4, 5, tzinfo=UTC))
        (datetime.date(2024, 3, 4), datetime.date(2024, 3, 4))
    """
    return (time + SESSION).date()


def _weekday(year: int, month: int, anchor: str) -> date:
    """The date of a month's weekday, such as its third Friday.

    Args:
        year: The year.
        month: The month.
        anchor: An ordinal and a weekday, such as ``third friday``.

    Returns:
        The date.
    """
    ordinal, name = anchor.split()
    first = date(year, month, 1)
    ahead = (WEEKDAYS.index(name) - first.weekday()) % 7
    return first + timedelta(days=ahead + 7 * ORDINALS.index(ordinal))


def last_trading_day(rule: LastDay, days: Sequence[date], year: int, month: int,
                     newest: date) -> date | None:  # fmt: skip
    """The last trading day in one month, counted in the series' sessions.

    Args:
        rule: The future's rule.
        days: The month's session dates with a bar, in order.
        year: The month's year.
        month: The month.
        newest: The newest session date of the series. A day that later bars could still
            move, such as the last bar of a month not yet over, gives None.

    Returns:
        The day, or None when the month's bars can't fix it yet.
    """
    if rule.anchor == "start":
        return days[rule.bars - 1] if len(days) >= rule.bars else None
    if rule.anchor == "end":
        end = date(year, month, calendar.monthrange(year, month)[1])
        if newest <= end:  # the month's last bar can still move
            return None
        base = len(days) - 1
    else:
        on = (
            _weekday(year, month, rule.anchor)
            if isinstance(rule.anchor, str)
            else date(year, month, min(rule.anchor, calendar.monthrange(year, month)[1]))
        )
        if newest < on:  # a bar on the day itself can still come
            return None
        base = sum(d <= on for d in days) - 1
    return days[base - rule.bars] if base - rule.bars >= 0 else None


def roll_bars(times: Sequence[datetime], contract: Contract) -> list[int]:
    """The bars on which a provider's series opens on the next contract.

    Each is the first bar after a contract's last trading day. A month in which the series
    starts is skipped, because its first bars are missing and so can't be counted.

    Args:
        times: The series' bar times, in order.
        contract: The future's contract, with its ``last_trading_day``.

    Returns:
        The roll bars' indices into ``times``, in order. None without a rule.
    """
    rule = contract.last_trading_day
    if rule is None or not times:
        return []
    sessions = [session_date(t) for t in times]
    months: dict[tuple[int, int], list[date]] = {}
    for d in sessions:
        days = months.setdefault((d.year, d.month), [])
        if not days or days[-1] != d:
            days.append(d)
    first, out = (sessions[0].year, sessions[0].month), []
    for (year, month), days in months.items():
        held = (month - rule.month - 1) % 12  # the contract month, from 0
        if (year, month) == first or MONTH_CODES[held] not in contract.months:
            continue
        last = last_trading_day(rule, days, year, month, sessions[-1])
        if last is not None and (after := bisect.bisect_right(sessions, last)) < len(times):
            out.append(after)
    return out


def _range_distance(value: float, low: float, high: float) -> float:
    """The log distance of ``value`` outside ``[low, high]``, or 0 when inside (#4350).

    Args:
        value: A positive bar price.
        low: The session's daily low.
        high: The session's daily high.

    Returns:
        The non-negative log distance outside ``[low, high]``.
    """
    if value < low:  # pragma: no mutate, equivalent: log(low / low) == 0.0
        return math.log(low / value)
    if value > high:
        return math.log(value / high)
    return 0.0


def hourly_on_contract(
    lines: Sequence[dict[str, Any]], daily: Sequence[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Drop hourly bars that sit far from their session's daily contract (#4350).

    Near a roll, Yahoo's hourly bars of some continuous futures jump between two contracts.
    This keeps each bar whose positive OHLC prices stay within :data:`HOURLY_RANGE_TOL` of the
    session's daily ``[Low, High]``. Flat daily bars (``Low == High``) use
    :data:`HOURLY_FLAT_TOL`. Sessions with no positive daily range stay untouched.

    Args:
        lines: The hourly stored lines.
        daily: The daily stored lines of the same future.

    Returns:
        The kept hourly lines, in their original order.
    """
    dnewest: dict[datetime, dict[str, Any]] = {}
    for line in daily:
        dnewest[datetime.fromisoformat(line["time"])] = line["values"]
    bounds: dict[date, tuple[float, float]] = {}
    for t in sorted(dnewest):
        low, high = dnewest[t].get("Low"), dnewest[t].get("High")
        if low is not None and high is not None and low > 0 and high > 0:
            bounds[session_date(t)] = (low, high)
    out: list[dict[str, Any]] = []
    for line in lines:
        bound = bounds.get(session_date(datetime.fromisoformat(line["time"])))
        if bound is None:
            out.append(line)
            continue
        low, high = bound
        tol = HOURLY_RANGE_TOL if high > low else HOURLY_FLAT_TOL
        prices = [v for k in OHLC if (v := line["values"].get(k)) is not None and v > 0]
        # pragma: no mutate, equivalent: math.log on float never equals 0.03 or 0.05
        if not prices or max(_range_distance(p, low, high) for p in prices) <= tol:
            out.append(line)
    return out


def _roll_indices(
    times: Sequence[datetime], contract: Contract, daily: Sequence[dict[str, Any]] | None
) -> list[int]:
    """The roll bar indices into ``times``, aligned to ``daily`` roll sessions when given (#4350).

    Args:
        times: The series' bar times, in order.
        contract: The future's contract.
        daily: Optional daily stored lines. When given, roll sessions come from the daily
            series so dropped hourly sessions cannot shift or skip a roll.

    Returns:
        Sorted unique roll indices into ``times``.
    """
    if not daily:
        return roll_bars(times, contract)
    dtimes = sorted({datetime.fromisoformat(line["time"]) for line in daily})
    roll_days = [session_date(dtimes[i]) for i in roll_bars(dtimes, contract)]
    sessions = [session_date(t) for t in times]
    out: list[int] = []
    for day in roll_days:
        i = bisect.bisect_left(sessions, day)
        if 0 < i < len(times) and (not out or out[-1] != i):
            out.append(i)
    return out


def adjusted(
    lines: Sequence[dict[str, Any]],
    contract: Contract,
    *,
    daily: Sequence[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """A provider's stored lines, back-adjusted by ratio at each roll of the contract's rule.

    Each bar before a roll is scaled by the roll bar's open over the last close, so the gap
    goes away. A later roll scales every bar before it too. A roll scales
    nothing when its open or its last close is missing or not above 0. Its ratio then has no
    meaning. Every line of a bar, each revision included, is scaled alike. When ``daily`` is
    given for an hourly series, off-contract bars are dropped first and rolls align to the
    daily series' roll sessions (#4350).

    Args:
        lines: The series' stored lines, as ``Store.records`` gives them.
        contract: The future's contract, with its ``last_trading_day``.
        daily: Optional daily stored lines of the same future, for hourly series (#4350).

    Returns:
        New lines in the same order, with each price field scaled.
    """
    if daily:
        lines = hourly_on_contract(lines, daily)
    newest: dict[datetime, dict[str, Any]] = {}
    for line in lines:  # the last line written for a bar is its newest
        newest[datetime.fromisoformat(line["time"])] = line["values"]
    times = sorted(newest)
    gaps: list[tuple[datetime, float]] = []
    for i in _roll_indices(times, contract, daily):
        opened, closed = newest[times[i]].get("Open"), newest[times[i - 1]].get("Close")
        if opened and closed and opened > 0 and closed > 0:
            gaps.append((times[i], opened / closed))
    if not gaps:
        return list(lines)
    factor, scale = 1.0, {}
    # Walk back once, so that each bar takes the product of the gaps of the rolls after it.
    for t in reversed(times):
        while gaps and gaps[-1][0] > t:
            factor *= gaps.pop()[1]
        scale[t] = factor
    out = []
    for line in lines:
        f = scale[datetime.fromisoformat(line["time"])]
        values = {k: v * f if k in PRICES and v is not None else v
                  for k, v in line["values"].items()}  # fmt: skip
        out.append(line | {"values": values})
    return out


def own_times(registry: Any, records: Mapping[Any, Sequence[dict[str, Any]]],
              tickers: Sequence[str]) -> dict[str, list[datetime]]:  # fmt: skip
    """Each future's own bar times, from the series that it is priced in.

    ``futures.priced`` finds a stated rule's roll bars in them. A market's times can't serve,
    because they carry a close forward over another market's days.

    Args:
        registry: The registry (``units.Registry``).
        records: Each source's stored lines.
        tickers: The tickers. Only those with a ``last_trading_day`` and lines count.

    Returns:
        The times, in order, by ticker.
    """
    out = {}
    for t in tickers:
        c, source = registry.tickers[t].contract, registry.tickers[t].price_in(records)
        if c is not None and c.last_trading_day is not None and source in records:
            out[t] = sorted({datetime.fromisoformat(line["time"]) for line in records[source]})
    return out


def adjusted_records(
    registry: Any,
    records: Mapping[Any, Sequence[dict[str, Any]]],
    *,
    daily: Mapping[Any, Sequence[dict[str, Any]]] | None = None,
) -> dict[Any, Any]:
    """The records, with each future's provider series back-adjusted at its rolls.

    Only a future whose contract has a ``last_trading_day`` and the adjustment ``ratio`` is
    adjusted. Its daily and its hourly sources are adjusted alike. Adjusting twice changes
    nothing: on adjusted lines, each roll's open already equals the last close. When ``daily``
    supplies a source's daily lines, off-contract hourly bars are dropped and rolls align to
    the daily series (#4350).

    Args:
        registry: The registry (``units.Registry``).
        records: Each source's stored lines.
        daily: Optional map from source to daily lines, for hourly futures (#4350).

    Returns:
        The records, with those series replaced.
    """
    out: dict[Any, Any] = dict(records)  # each source's lines, as given or adjusted
    daily_map = daily or {}
    for ticker in registry.tickers.values():
        for source in (*ticker.sources, *([ticker.hourly] if ticker.hourly else [])):
            if source in out:
                out[source] = ticker_lines(ticker, out[source], daily=daily_map.get(source))
    return out


def daily_sources(registry: Any, tickers: Sequence[str]) -> list[Any]:
    """Each ratio-adjusted future's daily price source, for filtering hourly bars (#4350).

    Args:
        registry: The registry (``units.Registry``).
        tickers: Ticker ids.

    Returns:
        The daily ``Source`` of each ticker whose contract has a ``last_trading_day`` and
        ratio adjustment.
    """
    return [
        t.price("daily")  # pragma: no mutate, equivalent: only HOURLY picks another source
        for name in tickers
        if (c := (t := registry.tickers[name]).contract) is not None
        and c.last_trading_day is not None
        and c.adjustment == "ratio"
    ]


def ticker_lines(
    ticker: Any,
    lines: Sequence[dict[str, Any]],
    *,
    daily: Sequence[dict[str, Any]] | None = None,
) -> Sequence[dict[str, Any]]:
    """One ticker's stored lines, back-adjusted at its rolls when it is such a future.

    Only a future whose contract has a ``last_trading_day`` and the adjustment ``ratio`` is
    adjusted. The research profile reads a ticker's lines through this, so that its returns
    agree with the harness's (#2910).

    Args:
        ticker: The ticker (``units.Ticker``).
        lines: Its lines, from one of its sources.
        daily: Optional daily stored lines of the same future, for hourly series (#4350).

    Returns:
        The adjusted lines, or ``lines`` itself for any other ticker.
    """
    c = ticker.contract
    if c is None or c.last_trading_day is None or c.adjustment != "ratio":
        return lines
    return adjusted(lines, c, daily=daily)
