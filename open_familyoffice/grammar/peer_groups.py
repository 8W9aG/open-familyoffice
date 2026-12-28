"""The ``kin`` and ``within`` operators: a book that compares each ticker with its group (#4585).

``kin`` finds a ticker's group from its returns: the node of ``to`` that it moves with most
closely. A bond fund follows a bond index, so its group is that index. The group is set once in
each calendar month, at the month's first week-end.

``within`` compares tickers only with their own group. In each group it buys the tickers with
the lowest values and sells short those with the highest. It keeps each position until its value
crosses the group's middle. It decides once a week, on the week's last bar.

A rule has no memory, so ``within`` plays the last ``weeks`` weeks again at each reading. Each
week's ranks are kept for the rest of the run, and worked out once.
"""

from __future__ import annotations

import math
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any, cast

import numpy as np

from open_familyoffice.rules.interpreter_context import Context, Node, Short

Read = Callable[[Node, Context, int], float]
Ranks = list[tuple[str, float, float, float]]  # a ticker, its percentile, group and group's share
DAY = 86_400  # seconds
MONDAY = 3  # 1970-01-01 was a Thursday, so the first Monday week began 3 days before it


def week_of(stamp: float) -> int:
    """The number of a time's calendar week, which starts on Monday, in UTC.

    Args:
        stamp: The time, in seconds since 1970.

    Returns:
        The week's number, 0 for the week of 1 January 1970.

    Examples:
        >>> [week_of(d * 86_400) for d in (0, 3, 4, 10, 11)]
        [0, 0, 1, 1, 2]
    """
    return math.floor((stamp / DAY + MONDAY) / 7)


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the numbers that a ``kin`` or a ``within`` node names.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: A count is not a whole number of at least 1. Or ``kin`` needs fewer than 3
            samples, or more than it reads. Or ``within`` doesn't keep ``0 < open < close < 1``.
    """
    from open_familyoffice.rules.spec import SpecError

    op = "kin" if "to" in args else "within"
    counts = ("samples", "least", "span") if op == "kin" else ("least", "weeks")
    for name in counts:
        number = float(parameters[args[name]])
        if not (number.is_integer() and number >= 1):
            raise SpecError(f"{where}.{op}.{name}: a whole number, at least 1")
    if op == "kin":
        if not 3 <= float(parameters[args["least"]]) <= float(parameters[args["samples"]]):
            raise SpecError(f"{where}.kin.least: at least 3, and at most samples")
    elif not 0 < float(parameters[args["open"]]) < float(parameters[args["close"]]) < 1:
        raise SpecError(f"{where}.within: open must be above 0 and below close, which is below 1")


def month_anchor(stamps: Sequence[float], i: int) -> int:
    """The bar that sets the group of bar ``i``: its month's first week-end, up to ``i``.

    Args:
        stamps: The times of the bars, in seconds since 1970, oldest first.
        i: The bar's index.

    Returns:
        The index of the first bar of the month that is the last of its week. It is ``i`` when
        the month has no such bar yet. The bars after ``i`` are not read.
    """
    now = datetime.fromtimestamp(stamps[i], UTC)
    first = bisect_left(stamps, datetime(now.year, now.month, 1, tzinfo=UTC).timestamp())
    week = week_of(stamps[first])
    return next((k for k in range(first, i) if week_of(stamps[k + 1]) != week), i)


def _changes(n: Node, ctx: Context, back: int, span: int, samples: int, read: Read) -> Any:
    """A node's changes over spans of bars that don't overlap, the newest first.

    Args:
        n: The node.
        ctx: The reading.
        back: The offset where the newest span ends.
        span: The bars in a span.
        samples: The most changes to read.
        read: The interpreter's ``value``.

    Returns:
        Each change as a ratio of two values, in an array. It is shorter when the node has no
        value further back.
    """
    levels = []
    for k in range(samples + 1):
        try:
            levels.append(read(n, ctx, back + k * span))
        except Short:
            break
    xs = np.array(levels)
    return xs[:-1] / xs[1:]


def kin(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> float:
    """The node of ``to`` whose changes have the highest correlation with those of ``of``.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset.
        read: The interpreter's ``value``.

    Returns:
        The node's place in ``to``, from 0. On a tie it is the first of them.

    Raises:
        Short: No node of ``to`` has ``least`` changes in common with ``of``.
    """
    stamps = ctx.priced_stamps()
    if back >= len(stamps):
        raise Short
    i = len(stamps) - 1 - back
    anchor = month_anchor(stamps, i)
    # A group depends only on the bars up to its anchor, so the whole run can keep it.
    kept = cast(dict[Any, Any], ctx.history)  # pragma: no mutate, equivalent: no-op
    # Any name works in the key, if no other operator uses it.
    name = "kin"  # pragma: no mutate, equivalent: see above
    key = (name, id(args), ctx.ticker, stamps[anchor])
    if key not in kept:
        samples, least, span = (int(ctx.number(args[k])) for k in ("samples", "least", "span"))
        start = back + i - anchor
        mine = _changes(args["of"], ctx, start, span, samples, read)
        best: tuple[float, int | None] = (-math.inf, None)
        for place, other in enumerate(args["to"]):
            theirs = _changes(other, ctx, start, span, samples, read)
            both = min(len(mine), len(theirs))
            if both < least or not mine[:both].std() or not theirs[:both].std():
                continue
            fit = float(np.corrcoef(mine[:both], theirs[:both])[0, 1])
            if fit > best[0]:
                best = (fit, place)
        kept[key] = best[1]
    if kept[key] is None:
        raise Short
    return float(kept[key])


def ranked(values: Mapping[str, tuple[float, float]], least: int) -> Ranks:
    """Each ticker's percentile in its group, and its group's share of the tickers.

    Args:
        values: Each ticker's value and group.
        least: The fewest tickers that a group needs. A smaller group is left out.

    Returns:
        A row for each ticker of a group that is large enough. Ties share their mean rank. The
        shares count only those tickers.

    Examples:
        >>> ranked({"A": (1.0, 0.0), "B": (3.0, 0.0), "C": (2.0, 1.0)}, 2)
        [('A', 0.5, 0.0, 1.0), ('B', 1.0, 0.0, 1.0)]
    """
    groups: dict[float, dict[str, float]] = {}
    for ticker, (value, group) in values.items():
        groups.setdefault(group, {})[ticker] = value
    large = {g: held for g, held in groups.items() if len(held) >= least}
    total = sum(map(len, large.values()))
    out: Ranks = []
    for group, held in sorted(large.items()):
        order = sorted(held.values())
        for ticker, value in held.items():
            below, upto = order.index(value), bisect_right(order, value)
            out.append((ticker, (below + upto + 1) / 2 / len(held), group, len(held) / total))
    return out


def _week(args: Mapping[str, Any], ctx: Context, week: int, read: Read) -> Ranks:
    """The ranks at one week's end.

    Args:
        args: The operator's fields.
        ctx: The reading.
        week: The week (:func:`week_of`).
        read: The interpreter's ``value``.

    Returns:
        The ranks (:func:`ranked`). A ticker with no bar in the week, no value or no group is
        left out.
    """
    values = {}
    end = ((week + 1) * 7 - MONDAY) * DAY  # the next Monday
    for ticker in ctx.tickers:
        mine = replace(ctx, ticker=ticker)
        stamps = mine.priced_stamps()
        i = bisect_left(stamps, end) - 1
        if i < 0 or week_of(stamps[i]) != week:
            continue
        back = len(stamps) - 1 - i
        try:
            value, group = read(args["of"], mine, back), read(args["by"], mine, back)
        except Short:
            continue
        if math.isfinite(value):
            values[ticker] = (value, group)
    return ranked(values, int(ctx.number(args["least"])))


def book(weeks: Sequence[Ranks], start: float, end: float) -> dict[str, float]:
    """The book after some weeks of ranks, from an empty one.

    Args:
        weeks: Each week's ranks, oldest first.
        start: The share of a group that each side opens, such as 0.2.
        end: The percentile that closes a position, such as 0.5 for the group's middle.

    Returns:
        The signed share of each held ticker. Each side of a group adds up to the group's share
        of the tickers.
    """
    longs, shorts = set[str](), set[str]()
    held: list[tuple[str, float, float, float]] = []
    for ranks in weeks:
        low = {t for t, p, _, _ in ranks if p <= start or (t in longs and p <= end)}
        high = {t for t, p, _, _ in ranks if p > 1 - start or (t in shorts and p >= 1 - end)}
        longs, shorts, held = low, high, ranks
    out: dict[str, float] = {}
    for side, sign in ((longs, 1.0), (shorts, -1.0)):
        counts: dict[float, int] = {}
        for ticker, _, group, _ in held:
            counts[group] = counts.get(group, 0) + (ticker in side)
        for ticker, _, group, share in held:
            if ticker in side:
                out[ticker] = sign * share / counts[group]
    return out


def within(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> float:
    """The signed share that the ticker has in the book of its group.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset. Only 0, the newest bar, has a book.
        read: The interpreter's ``value``.

    Returns:
        The share: above 0 for a low value, below 0 for a high one, and 0 when it isn't held.

    Raises:
        Short: ``back`` isn't 0.
    """
    if back:
        raise Short
    # Any key of its own works.
    key: Any = ("within", id(args))  # pragma: no mutate, equivalent: see above
    found = ctx.arrays.get(key)  # pragma: no mutate, equivalent: a miss works it out again
    if found is None:
        # The ticker with the most bars gives the calendar.
        clocks = (replace(ctx, ticker=t).priced_stamps() for t in ctx.tickers)
        ends = {week_of(s): s for s in max(clocks, key=len)}  # each week's last bar
        kept = cast(dict[Any, Any], ctx.history)  # pragma: no mutate, equivalent: no-op
        weeks = []
        for week in list(ends)[-int(ctx.number(args["weeks"])) :]:
            # A week that has a new last bar is read again.
            at = (*key, week, ends[week])
            if at not in kept:
                kept[at] = _week(args, ctx, week, read)
            weeks.append(kept[at])
        found = book(weeks, ctx.number(args["open"]), ctx.number(args["close"]))
        ctx.arrays[key] = found  # pragma: no mutate, equivalent: a miss works it out again
    return float(found.get(ctx.ticker, 0.0))
