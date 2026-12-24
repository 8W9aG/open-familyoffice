"""The input ``gap``: the change across the newest break in a ticker's bars.

A currency pair trades all week and stops for the weekend. Yahoo's hourly bars of a pair
stop on Friday at about 21:00 UTC. They start again on Sunday at 23:00 UTC. So a break of
more than a day between two bars is a weekend or a holiday. The change across it is the
weekend gap of Dao, McGroarty and Urquhart (2016).

A backtest reads a rule again at each bar, on a feed that only grows (:mod:`tracks`). So each
reading keeps the values found, and adds a value only for each new bar.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from open_familyoffice.rules.spec import Parameters, SpecError

HOUR = 3600.0  # seconds
NAME = "gap"  # the operator


@dataclass
class Gaps:
    """One ticker's gap values, found up to the newest bar that a reading has seen."""

    stamps: list[float]  # the times of the ticker's bars with a close, which grow in place
    after: int = 0  # the index of the first bar after the newest break, 0 before any break
    values: list[float] = field(default_factory=list)  # one value for each bar


def check_params(args: Mapping[str, Any], parameters: Parameters, where: str) -> None:
    """Check the numbers of a ``gap`` node.

    Args:
        args: The node's fields, ``hours`` and ``hold``.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: ``hours`` isn't above 0, or ``hold`` isn't a whole number of 1 or more.
    """
    hours, hold = (float(parameters[args[k]]) for k in ("hours", "hold"))
    if not (math.isfinite(hours) and hours > 0):
        raise SpecError(f"{where}.{NAME}.hours: {args['hours']} must be positive")
    if not (hold.is_integer() and hold >= 1):
        raise SpecError(f"{where}.{NAME}.hold: {args['hold']} must be a whole number, at least 1")


def values(stamps: list[float], closes: list[float], hours: float, hold: int,
           state: Gaps | None = None) -> Gaps:  # fmt: skip
    """The gap at each bar, from the bars that ``state`` hasn't seen.

    A break is a time of at least ``hours`` between two bars with a close. At bar i, the value
    is ln(close after / close before) across the newest break up to bar i. It has a value
    only when the first bar after that break is bar i or fewer than ``hold`` bars before it.
    At other bars, the value is NaN, so a comparison with it is false, and the ticker isn't
    held there.

    Args:
        stamps: The times of the ticker's bars with a close, oldest first, in seconds.
        closes: The closes of the same bars.
        hours: The shortest break, in hours.
        hold: The count of bars after a break that have a value.
        state: The values found at an earlier reading of the same bars, or None.

    Returns:
        The state, with a value for each bar.

    Examples:
        >>> day = 24 * HOUR
        >>> out = values([0.0, HOUR, 3 * day, 3 * day + HOUR], [1.0, 1.0, 2.0, 3.0], 24, 2)
        >>> [round(v, 4) for v in out.values[2:]]
        [0.6931, 0.6931]
    """
    if state is None or state.stamps is not stamps:
        state = Gaps(stamps)
    for i in range(len(state.values), len(stamps)):
        if i and stamps[i] - stamps[i - 1] >= hours * HOUR:
            state.after = i
        j = state.after
        fresh = j > 0 and i - j < hold and closes[j - 1] > 0 and closes[j] > 0
        state.values.append(math.log(closes[j] / closes[j - 1]) if fresh else math.nan)
    return state


def on_bars(ctx: Any, args: Mapping[str, Any]) -> list[float]:
    """A ticker's gap at each of its bars with a close, as ``price`` reads them.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        args: The node's fields, ``hours`` and ``hold``, which name parameters.

    Returns:
        The values, oldest first.
    """
    hours, hold = ctx.number(args["hours"]), int(ctx.number(args["hold"]))
    stamps, closes = ctx.priced_stamps(), ctx.values("price", {})
    key = (NAME, ctx.ticker, str(hours), str(hold))
    found = values(stamps, closes, hours, hold, ctx.history.get(key))
    ctx.history[key] = found
    return found.values
