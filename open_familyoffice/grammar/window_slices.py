"""A window of a pair of bar inputs, read as slices of the inputs (#1748).

``interpreter._window_slice`` reads a windowed operator's child at each bar of the window.
A child such as ``ratio(ticker(GLD), price)`` only combines inputs on the ticker's bars.
For such a child, :func:`sliced` reads each input once and combines the slices. The values
are those of one ``interpreter.value`` call a bar, and it raises :class:`Short` in the same
cases.
"""

from __future__ import annotations

from open_familyoffice.rules.interpreter_context import BARS, INPUTS, Context, Node, Short, clock_of

SLICED = ("ratio", "difference")  # the pair operators that sliced reads a window of at once
_ON_BARS = ("series", "cot")  # the inputs that stay on the ticker's bars below a bar node


def sliceable(n: Node, ctx: Context) -> bool:
    """Whether :func:`sliced` gives the same window as one ``interpreter.value`` call a bar.

    The node must be ``ratio`` and ``difference`` nodes over inputs, and every one of them must
    read on the ticker's bars. Then no node below changes the reading's clock
    (``interpreter_context._clocked``).

    Args:
        n: The node.
        ctx: The reading. Only its clocks' cache is used.

    Returns:
        True when the node can be read as slices.
    """
    [(op, args)] = n.items()
    clock = clock_of(n, ctx.clocks)
    if op in SLICED:
        return clock == BARS and sliceable(args["a"], ctx) and sliceable(args["b"], ctx)
    # regime and calm read through regime_reads in value(), not through ctx.input.
    return op in INPUTS and op not in ("regime", "calm") and (clock == BARS or op in _ON_BARS)


def sliced(n: Node, count: int, ctx: Context, back: int) -> list[float]:
    """The ``count`` values of a :func:`sliceable` node that end at ``back``, oldest first.

    Each input is sliced once, as ``interpreter._window_slice`` slices a bare input. The pairs
    combine the slices value by value, in the floats that ``interpreter._pair`` gives.

    Args:
        n: The node.
        count: How many values.
        ctx: The reading, on the ticker's bars.
        back: The offset of the newest value.

    Returns:
        The values.

    Raises:
        Short: An input has fewer than ``back + count`` values, or a ratio's denominator is
            0 in the window. ``interpreter.value`` raises it at that bar, so the window has
            no value.
    """
    [(op, args)] = n.items()
    if op in INPUTS:
        xs, end = ctx.input(op, args or {})
        if end - back - count < 0:
            raise Short
        return xs[end - back - count : end - back]
    a, b = sliced(args["a"], count, ctx, back), sliced(args["b"], count, ctx, back)
    # pragma: no mutate, equivalent: both slices hold count values, so zip's strict is moot
    if op == "difference":
        return [x - y for x, y in zip(a, b, strict=True)]  # pragma: no mutate
    if 0.0 in b:
        raise Short
    return [x / y for x, y in zip(a, b, strict=True)]  # pragma: no mutate, equivalent: as above
