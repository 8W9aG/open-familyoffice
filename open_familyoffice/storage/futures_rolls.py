"""A provider's continuous futures series, back-adjusted at each roll by a stated rule (#2836).

Yahoo's continuous futures put one contract after the next with no adjustment. So the first
bar after each contract's last trading day opens on the next contract. The gap from the last
close to that open is the difference between two contract months, which no holder earned.
A future's ``contract.last_trading_day`` (:class:`contracts.LastDay`) states that day.
:func:`adjusted` scales every bar before each roll by the roll bar's open over the last close,
so that the gap goes away. The roll bar keeps its move from open to close. Scaling by a ratio,
not by a difference, keeps every price above 0 and keeps a ratio of two futures meaningful.

Yahoo sometimes changes contract a session or two from the stated day, for example after a day
with no bar. Then the stated bar has no gap, and the real gap stays in the series as a return.
So :func:`rolls` moves such a roll to the near session that has the jump (#4029).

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
from itertools import pairwise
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
# When a daily roll moves to a session near its stated one. The maintainer chose the rule on
# #4029, and the numbers were set there before any backtest was rerun.
NEAR = 2  # the most sessions that a roll moves
FAR_LARGER = 5.0  # the jump is more than this many times the gap at the stated roll bar
LEAST_JUMP = math.log(1.05)  # the least jump that moves a roll, as a log return
CONTRACT = "contract"  # an adjusted line's key: how many rolls the series had by its bar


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
    """The bars on which the stated rule puts a series on the next contract.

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
    dnewest = _newest(daily)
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


def _log_move(price: float | None, last: float | None) -> float:
    """The log return from the last close to a price.

    Args:
        price: The price.
        last: The last close.

    Returns:
        The return. It is 0 when either price is missing or not above 0.
    """
    return math.log(price / last) if price and last and price > 0 and last > 0 else 0.0


def _newest(lines: Sequence[dict[str, Any]]) -> dict[datetime, dict[str, Any]]:
    """Each bar's newest values. The last line written for a bar is its newest.

    Args:
        lines: The series' stored lines.

    Returns:
        The values, by the bar's time.
    """
    return {datetime.fromisoformat(line["time"]): line["values"] for line in lines}


def rolls(newest: Mapping[datetime, Mapping[str, Any]], contract: Contract) -> list[int]:
    """The bars on which a series opens on the next contract, by the stated rule and the prices.

    A daily roll moves from its stated bar to the bar with the largest jump within
    :data:`NEAR` sessions (#4029). That jump must be above :data:`LEAST_JUMP`, and more than
    :data:`FAR_LARGER` times the gap at the stated bar. A jump is the smaller of two moves from
    the last close: to the open, and to the close. They must have the same sign, so one false
    open doesn't move a roll.

    An hourly series keeps its stated rolls. Near a roll, its bars go back and forth between
    two contracts, so its largest gap says nothing. A rule whose ``moves`` is False keeps them
    too.

    The rule reads up to :data:`NEAR` sessions after the stated bar. So a live run can see a
    roll move for that long, as it sees a new roll rescale the bars before it.

    Args:
        newest: Each bar's newest values, by its time.
        contract: The future's contract, with its ``last_trading_day``.

    Returns:
        The roll bars' indices into the sorted times, in order.
    """
    times = sorted(newest)
    stated, rule = roll_bars(times, contract), contract.last_trading_day
    if rule is None or not rule.moves or len({session_date(t) for t in times}) < len(times):
        return stated

    def jump(i: int) -> float:
        """The size of a bar's jump that lasts to its close, or 0.

        Args:
            i: The bar.

        Returns:
            The size, as a log return.
        """
        bar, last = newest[times[i]], newest[times[i - 1]].get("Close")
        opened, closed = _log_move(bar.get("Open"), last), _log_move(bar.get("Close"), last)
        return min(abs(opened), abs(closed)) if opened * closed > 0 else 0.0

    out = []
    for i in stated:
        # The first bar has no close before it, so it can't be a roll.
        gap = abs(_log_move(newest[times[i]].get("Open"), newest[times[i - 1]].get("Close")))
        best = max(range(max(1, i - NEAR), min(len(times), i + NEAR + 1)), key=jump)
        out.append(best if jump(best) > max(LEAST_JUMP, FAR_LARGER * gap) else i)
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

    Each line also gets :data:`CONTRACT`. On the scaled prices a moved roll has no jump left, so
    the prices can't show it again. The key keeps it for :func:`own_rolls`, and lines that have
    the key are not adjusted again.

    Args:
        lines: The series' stored lines, as ``Store.records`` gives them.
        contract: The future's contract, with its ``last_trading_day``.
        daily: Optional daily stored lines of the same future, for hourly series (#4350).

    Returns:
        New lines in the same order, with each price field scaled. With nothing to scale, the
        lines as they are.
    """
    if any(CONTRACT in line for line in lines):
        return list(lines)
    if daily:
        lines = hourly_on_contract(lines, daily)
    newest = _newest(lines)
    times = sorted(newest)
    found = _roll_indices(times, contract, daily) if daily else rolls(newest, contract)
    bars = [times[i] for i in found]
    gaps: list[tuple[datetime, float]] = []
    for i in found:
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
        time = datetime.fromisoformat(line["time"])
        f = scale[time]
        values = {k: v * f if k in PRICES and v is not None else v
                  for k, v in line["values"].items()}  # fmt: skip
        out.append(line | {"values": values, CONTRACT: bisect.bisect_right(bars, time)})
    return out


def _rolled(lines: Sequence[dict[str, Any]], contract: Contract) -> list[datetime]:
    """The roll bars' times in one series, from its adjusted lines or its raw ones.

    Args:
        lines: The series' lines, from :func:`adjusted` or as stored.
        contract: The future's contract, with its ``last_trading_day``.

    Returns:
        The times, in order. When a roll bar of adjusted lines was dropped since, as a bad
        print is, its roll is on the next bar.
    """
    count = {datetime.fromisoformat(line["time"]): line[CONTRACT]
             for line in lines if CONTRACT in line}  # fmt: skip
    if count:
        times = sorted(count)
        return [t for last, t in pairwise(times) if count[t] > count[last]]
    newest = _newest(lines)
    times = sorted(newest)
    return [times[i] for i in rolls(newest, contract)]


def own_rolls(registry: Any, records: Mapping[Any, Sequence[dict[str, Any]]],
              tickers: Sequence[str]) -> dict[str, list[datetime]]:  # fmt: skip
    """Each future's roll bars, from the series that it is priced in.

    ``futures.priced`` charges each roll on them. They come from the future's own bars. A
    market's times can't serve, because they carry a close forward over another market's days.

    Args:
        registry: The registry (``units.Registry``).
        records: Each source's lines, adjusted or as stored.
        tickers: The tickers. Only those with a ``last_trading_day`` and lines count.

    Returns:
        The roll bars' times, in order, by ticker.
    """
    out = {}
    for t in tickers:
        c, source = registry.tickers[t].contract, registry.tickers[t].price_in(records)
        if c is not None and c.last_trading_day is not None and source in records:
            out[t] = _rolled(records[source], c)
    return out


def adjusted_records(
    registry: Any,
    records: Mapping[Any, Sequence[dict[str, Any]]],
    *,
    daily: Mapping[Any, Sequence[dict[str, Any]]] | None = None,
) -> dict[Any, Any]:
    """The records, with each future's provider series back-adjusted at its rolls.

    Only a future whose contract has a ``last_trading_day`` and the adjustment ``ratio`` is
    adjusted, in its daily and its hourly sources. Adjusting twice changes nothing, because
    adjusted lines carry :data:`CONTRACT`. When ``daily`` supplies a source's daily lines,
    off-contract hourly bars are dropped and rolls align to the daily series (#4350).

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
