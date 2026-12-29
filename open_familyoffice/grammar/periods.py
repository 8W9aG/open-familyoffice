"""The ``period_first`` and ``period_min`` operators: a child read in a calendar block (#2470).

A block is a run of ``months`` calendar months, counted from January. So 12 gives the
calendar year, and 1 gives the calendar month. ``period_first`` reads its child at the block's
first bar. A rule that ranks on it keeps the same holdings for the whole block. ``period_min``
reads the child's lowest value from the block's first bar to this bar. With it, a rule can
sell a holding for the rest of its month.

A bar is in the block of the time that the rule acts on it. That time is the start of the
next bar, or ``now`` for the newest bar. That is the time that ``clock`` reads (#1235). So on
the first tick of a year, the newest bar, from 31 December, is the first bar of the year's
block.

A currency pair's daily bars have no Friday since August 2010, and the bar dated Sunday holds
Friday's session (:func:`bartime.session`). So a time on a weekend counts as that Friday (#4811).
Else, in a month that ends on a Friday, the bar of its last Thursday would start the next
month's block.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any

from open_familyoffice.rules.bartime import currency_pair, session
from open_familyoffice.rules.interpreter_context import Context, Node, Short

YEAR = 12  # a block's months must divide a year, so the blocks line up with January
DAY = 86400  # seconds


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the number of months that a block operator names.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: ``months`` is not a whole number that divides 12.
    """
    from open_familyoffice.rules.spec import SpecError

    months = float(parameters[args["months"]])
    if not (months.is_integer() and months >= 1 and YEAR % months == 0):
        raise SpecError(f"{where}.months: a whole number that divides {YEAR}")


def block(stamp: float, months: int) -> int:
    """The number of the block of ``months`` months that a time falls in, in UTC.

    Args:
        stamp: The time, as POSIX seconds.
        months: The block's length in months.

    Returns:
        The block's number. Two times are in one block when their numbers are equal.

    Examples:
        >>> jan, dec = datetime(2024, 1, 1, tzinfo=UTC), datetime(2023, 12, 31, tzinfo=UTC)
        >>> block(jan.timestamp(), 12) - block(dec.timestamp(), 12)
        1
        >>> block(jan.timestamp(), 1) == block(datetime(2024, 1, 31, tzinfo=UTC).timestamp(), 1)
        True
    """
    day = datetime.fromtimestamp(stamp, UTC)
    return (day.year * YEAR + day.month - 1) // months


def first_offset(ctx: Context, back: int, months: int) -> int:
    """The number of bars from the bar ``back`` bars before the last to its block's first bar.

    Args:
        ctx: The reading, on the ticker's bars.
        back: The offset of the bar.
        months: The block's length in months.

    Returns:
        The number of bars back from that bar, 0 when it is the block's first bar. When the
        ticker's first bar is in the block, it is the block's first bar.

    Raises:
        Short: The ticker has no bar at ``back``.
    """
    stamps = ctx.priced_stamps()
    i = len(stamps) - 1 - back
    if i < 0:
        raise Short
    pair = currency_pair(ctx.data, ctx.ticker)

    def of(stamp: float) -> int:
        """The block of a time on the bars' grid. A pair's Sunday bar is its Friday.

        Args:
            stamp: The time, as POSIX seconds.

        Returns:
            The block's number.
        """
        if pair:
            stamp = session(datetime.fromtimestamp(stamp, UTC)).timestamp()
        return block(stamp, months)

    # The newest bar acts at now. Each older bar acts at the start of the bar after it.
    acts = stamps[i + 1] if i + 1 < len(stamps) else ctx.now.timestamp() if ctx.now else stamps[i]
    if stamps[-1] % DAY == 0:  # daily bars: a tick some minutes after 00:00 acts on the day's bar
        acts -= acts % DAY
    own = of(acts)
    j = i
    # Bar j - 1 acts at stamps[j], so it is in the block when stamps[j] is.
    while j > 0 and of(stamps[j]) == own:
        j -= 1
    return i - j


def read(op: str, args: Mapping[str, Any], ctx: Context, back: int,
         value: Callable[[Node, Context, int], float]) -> float:  # fmt: skip
    """The value of a block operator, ``back`` bars before the last.

    Args:
        op: ``period_first`` or ``period_min``.
        args: Its fields.
        ctx: The reading, on the ticker's bars.
        back: The offset.
        value: The interpreter's ``value``, which reads a node.

    Returns:
        The child at the block's first bar, or the child's lowest value in the block so far.
        ``Short`` comes through when the ticker has no bar at ``back``, or when the child has
        no value at a bar that this reads.
    """
    span = first_offset(ctx, back, int(ctx.number(args["months"])))
    if op == "period_first":
        return value(args["of"], ctx, back + span)
    return min(value(args["of"], ctx, back + k) for k in range(span + 1))
