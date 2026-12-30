"""A window of sums and counts, read as arrays of the bar inputs.

``band`` reads its child at each bar of its window. Take this child, with ``month`` as 720::

    sum(clock(America/New_York) >= $start and return(price, one) > $zero, month)

It counts the bars where a condition holds. One ``interpreter.value`` call a bar reads each
bar 720 times. :func:`newest` reads each input once, and takes each count from a running
total. The values are the same, because a condition is 1 or 0 and the totals never round.

A sum of other values, such as traded volume, could round in a running total. So each such sum
adds its own window with the ``sum`` that the interpreter uses, and the values are the same
too. Only the child's values are read once.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import numpy as np

from open_familyoffice.rules.interpreter_context import Context, Node, Short

READ = ("price", "ticker", "volume", "clock")  # the inputs that it reads
COMPARED: dict[str, Callable[[Any, Any], Any]] = {
    "gt": np.greater, "lt": np.less, "ge": np.greater_equal, "le": np.less_equal,
}  # fmt: skip
JOINED: dict[str, Callable[[Any], Any]] = {
    "and": np.logical_and.reduce, "or": np.logical_or.reduce,
}  # fmt: skip


def room(n: Node, ctx: Context) -> float:
    """How many of its newest values :func:`_window` can read of a node.

    Args:
        n: The node.
        ctx: The reading.

    Returns:
        The count. It is infinite for a parameter, and 0 or less when there are too few bars.
        It is 0 for a node with an operator that this module doesn't read.
    """
    [(op, args)] = n.items()
    if op in READ:
        return ctx.input(op, args or {})[1]
    if op == "value":
        return math.inf
    if op == "return":
        return room(args["of"], ctx) - int(ctx.number(args["window"]))
    if op == "sum":
        return room(args["of"], ctx) - int(ctx.number(args["window"])) + 1
    if op in ("difference", "ratio") or op in COMPARED:
        return min(room(args["a"], ctx), room(args["b"], ctx))
    if op in JOINED:
        return min(room(child, ctx) for child in args["of"])
    return 0


def _window(n: Node, count: int, ctx: Context, back: int) -> Any:
    """The ``count`` values of a node that end at ``back``, oldest first.

    Args:
        n: The node, with :func:`room` for ``back + count`` values.
        count: How many values.
        ctx: The reading.
        back: The offset of the newest value.

    Returns:
        The values, as an array. A condition's values are true or false.

    Raises:
        Short: A return starts at 0 in the window, or a ratio's denominator is 0 in it.
    """
    [(op, args)] = n.items()
    if op in READ:
        xs, end = ctx.input(op, args or {})
        return np.array(xs[end - back - count : end - back])
    if op == "value":
        return np.full(count, ctx.number(args["name"]))
    if op == "return":
        window = int(ctx.number(args["window"]))
        xs = _window(args["of"], count + window, ctx, back)
        if not xs[:count].all():
            raise Short
        return xs[window:] / xs[:count] - 1
    if op == "sum":
        window = int(ctx.number(args["window"]))
        held = _window(args["of"], count + window - 1, ctx, back)
        if held.dtype != bool:  # a running total of these could round
            xs = held.tolist()
            return np.array([sum(xs[k : k + window]) for k in range(count)])
        totals = np.concatenate([[0.0], np.cumsum(held)])  # whole numbers: no rounding
        return totals[window:] - totals[:count]
    if op in JOINED:
        return JOINED[op]([_window(child, count, ctx, back) for child in args["of"]])
    a, b = _window(args["a"], count, ctx, back), _window(args["b"], count, ctx, back)
    if op == "ratio":
        if not b.all():
            raise Short
        return a / b
    return a - b if op == "difference" else COMPARED[op](a, b)


def newest(n: Node, count: int, ctx: Context, back: int) -> list[float]:
    """A node's values from ``back`` to earlier bars, newest first, as far as arrays read them.

    Args:
        n: The node.
        count: The most values to read.
        ctx: The reading.
        back: The offset of the newest value.

    Returns:
        At most ``count`` values. The list is shorter when the bars run out. It is empty for
        a node that this module doesn't read, and when a return in the window starts at 0 or
        a ratio's denominator is 0 there.
        The caller reads the rest with ``interpreter.value``, which raises :class:`Short` at
        the bar that has no value.
    """
    have = min(count, room(n, ctx) - back)
    if have <= 0:
        return []
    try:
        xs = _window(n, int(have), ctx, back)[::-1]
        # numpy reads None as float too.
        out: list[float] = xs.astype(float).tolist()  # pragma: no mutate, equivalent: as above
    except Short:
        return []
    return out
