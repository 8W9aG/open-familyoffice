"""A window of counts of conditions, read as arrays of the bar inputs.

``band`` reads its child at each bar of its window. A child such as
``sum(clock(America/New_York) >= $start and return(price, one) > $zero, month)`` counts the
bars where a condition holds, so one ``interpreter.value`` call a bar reads each bar ``month``
times. :func:`newest` reads each input once, and takes each count from a running total. A
condition is 1 or 0, so the totals are whole numbers and the counts are exact. The values are
those of one ``interpreter.value`` call a bar.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import numpy as np

from open_familyoffice.interpreter_context import Context, Node, Short

READ = ("price", "clock")  # the inputs that it reads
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
        It is 0 for a node with an operator that this module doesn't read, and for a ``sum``
        of anything but conditions, whose running total could round.
    """
    [(op, args)] = n.items()
    if op in READ:
        return ctx.input(op, args or {})[1]
    if op == "value":
        return math.inf
    if op == "return":
        return room(args["of"], ctx) - int(ctx.number(args["window"]))
    if op == "sum" and next(iter(args["of"])) in (*COMPARED, *JOINED):
        return room(args["of"], ctx) - int(ctx.number(args["window"])) + 1
    if op == "difference" or op in COMPARED:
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
        Short: A return starts at 0 in the window.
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
        totals = np.concatenate([[0.0], np.cumsum(held)])  # whole numbers: no rounding
        return totals[window:] - totals[:count]
    if op in JOINED:
        return JOINED[op]([_window(child, count, ctx, back) for child in args["of"]])
    a, b = _window(args["a"], count, ctx, back), _window(args["b"], count, ctx, back)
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
        a node that this module doesn't read, and when a return in the window starts at 0.
        The caller reads the rest with ``interpreter.value``, which raises :class:`Short` at
        the bar that has no value.
    """
    have = min(count, room(n, ctx) - back)
    if have <= 0:
        return []
    try:
        out: list[float] = _window(n, int(have), ctx, back)[::-1].astype(float).tolist()
    except Short:
        return []
    return out
