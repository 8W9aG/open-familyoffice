"""``panel_forecast``: one regression over all of a rule's tickers, refit as time moves on (#2092).

``forecast`` fits each ticker on its own window. This operator pools the tickers' samples and
fits them together, on every sample since a fixed day. #2076's volatility forecast does so. A
sample is a ticker's ``x`` at one bar and its ``y`` at the next bar.

A fit reads no state but the bars, so a run that starts later makes the same fits. The fit
changes every ``step`` days of the panel's calendar. The calendar is that of the ticker with
the most bars since the first day.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.overnight.opens import NEW_YORK
from open_familyoffice.rules.interpreter_context import Context, Node, Short

Read = Callable[[Node, Context, int], float]


@dataclass
class Rows:
    """One ticker's samples, worked out up to the newest bar that a fit has read."""

    bars: Any  # the feed's list of the ticker's prices, which grows in place
    next: int  # the index of the next sample's first bar
    stamps: list[float] = field(default_factory=list)  # the time of each sample's y
    rows: list[list[float]] = field(default_factory=list)  # each sample's 1, x and y


@dataclass
class Panel:
    """One operator's samples and its last fit."""

    rows: dict[str, Rows] = field(default_factory=dict)
    calendar: Any = None  # the price list of the calendar's ticker at the last fit
    cutoff: float = -math.inf  # the time of the last day that the fit reads
    beta: np.ndarray | None = None  # the intercept and each x's coefficient, or None


def first_day(number: float) -> datetime:
    """The start of the day that a ``from`` parameter names.

    Args:
        number: The day, such as 20230103.

    Returns:
        00:00 in New York on that day. A number that names no day is a ``ValueError``.

    Examples:
        >>> first_day(20230103).isoformat()
        '2023-01-03T00:00:00-05:00'
    """
    return datetime.strptime(f"{number:.0f}", "%Y%m%d").replace(tzinfo=NEW_YORK)


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the numbers that a ``panel_forecast`` names.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: ``from`` is no day, or ``least`` or ``step`` is not a whole number of at
            least 1.
    """
    from open_familyoffice.rules.spec import SpecError

    try:
        first_day(float(parameters[args["from"]]))
    except ValueError:
        raise SpecError(f"{where}.panel_forecast.from: give a day as YYYYMMDD") from None
    for name in ("least", "step"):
        number = float(parameters[args[name]])
        if not (number.is_integer() and number >= 1):
            raise SpecError(f"{where}.panel_forecast.{name}: a whole number, at least 1")


def _extend(found: Rows, args: Mapping[str, Any], ctx: Context, cutoff: float, read: Read) -> None:
    """Add a ticker's samples whose ``y`` is known at ``cutoff``.

    A ``y`` is known at the time of its bar, or one bar later for ``log_hold``.

    Args:
        found: The ticker's samples.
        args: The operator's fields.
        ctx: The reading, at the ticker.
        cutoff: The time of the last day that the fit reads.
        read: The interpreter's ``value``.
    """
    from open_familyoffice.overnight.reads import HOLD
    from open_familyoffice.rules.spec import uses

    stamps = ctx.priced_stamps()
    newest = len(stamps) - 1
    # log_hold's y needs the open of the bar after it (#2600). So its sample is fitted only
    # when that bar is at or before the cutoff, whenever the run started.
    lead = 1 if uses(args["y"], HOLD) else 0
    while found.next + lead < newest and stamps[found.next + 1 + lead] <= cutoff:
        back = newest - found.next
        found.next += 1
        try:
            row = [1.0, *(read(x, ctx, back) for x in args["x"]), read(args["y"], ctx, back - 1)]
        except Short:
            continue
        if all(map(math.isfinite, row)):
            found.stamps.append(stamps[found.next])
            found.rows.append(row)


def _fit(state: Panel, args: Mapping[str, Any], ctx: Context, first: float, cutoff: float,
         read: Read) -> np.ndarray | None:  # fmt: skip
    """The pooled OLS fit of every ticker's samples up to ``cutoff``.

    Args:
        state: The samples so far, which this extends.
        args: The operator's fields.
        ctx: The reading.
        first: The time of the first day that a sample may read.
        cutoff: The time of the last day.
        read: The interpreter's ``value``.

    Returns:
        The intercept and each coefficient, or None with no more samples than those.
    """
    pooled: list[list[float]] = []
    for ticker in ctx.tickers:
        mine = replace(ctx, ticker=ticker)
        bars = ctx.data.ticker(ticker)
        found = state.rows.get(ticker)
        if found is None or found.bars is not bars:  # new, or the feed rebuilt its view
            found = Rows(bars, bisect.bisect_left(mine.priced_stamps(), first))
            state.rows[ticker] = found
        _extend(found, args, mine, cutoff, read)
        pooled += found.rows[: bisect.bisect_right(found.stamps, cutoff)]
    if len(pooled) <= len(args["x"]) + 1:
        return None
    table = np.array(pooled)
    beta: np.ndarray = np.linalg.lstsq(table[:, :-1], table[:, -1], rcond=None)[0]
    return beta


def _due(args: Mapping[str, Any], ctx: Context) -> tuple[float, float, Any]:
    """The last day that the fit of this reading reads, worked out once for all the tickers.

    Args:
        args: The operator's fields.
        ctx: The reading.

    Returns:
        The time of the panel's first day, that of the fit's last day, and the price list of
        the calendar's ticker. The last day is infinitely early when the panel has fewer than
        ``least`` days.
    """
    key = ("panel", str(id(args)))
    kept = ctx.arrays.get(key)  # pragma: no mutate, equivalent: a miss works it out again
    if kept is not None:
        return kept  # type: ignore[no-any-return]
    first = first_day(ctx.number(args["from"])).timestamp()
    least, step = int(ctx.number(args["least"])), int(ctx.number(args["step"]))
    best, days = ctx.ticker, list[float]()  # the longest list of days since the first one
    for ticker in ctx.tickers:
        stamps = replace(ctx, ticker=ticker).priced_stamps()
        if len(stamps) - (start := bisect.bisect_left(stamps, first)) > len(days):
            best, days = ticker, stamps[start:]
    count = len(days)
    cutoff = days[least + step * ((count - least) // step) - 1] if count >= least else -math.inf
    ctx.arrays[key] = (first, cutoff, ctx.data.ticker(best))
    return first, cutoff, ctx.data.ticker(best)


def forecast(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> float:
    """The ticker's next ``y``, from its ``x`` now and the fit of all the tickers.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset, which must be 0.
        read: The interpreter's ``value``.

    Returns:
        The forecast.

    Raises:
        Short: The panel has fewer than ``least`` days, or the ticker's ``x`` has no value.
        ValueError: ``back`` isn't 0. The fit is the one of now, so an earlier forecast would
            read later samples.
    """
    if back:
        raise ValueError("panel_forecast is read at the newest bar only, not under a window or lag")
    first, cutoff, calendar = _due(args, ctx)
    if cutoff == -math.inf:
        raise Short
    history: dict[Any, Any] = ctx.history
    state = history.setdefault(("panel", str(id(args))), Panel())
    if state.calendar is not calendar or state.cutoff != cutoff:
        state.beta = _fit(state, args, ctx, first, cutoff, read)
        state.calendar, state.cutoff = calendar, cutoff
    if state.beta is None:
        raise Short
    out = float(state.beta @ np.array([1.0, *(read(x, ctx, 0) for x in args["x"])]))
    if not math.isfinite(out):
        raise Short
    return out
