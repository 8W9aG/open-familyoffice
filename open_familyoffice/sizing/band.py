"""The ``band`` operator of the rule grammar: a side opens at one line and closes at another.

A pairs rule opens at a large stretch and keeps the position until the stretch is gone. A rule
has no memory, so :func:`state` finds the state from past bars. It starts at the newest bar
and reads back until one bar decides. :func:`count_windows.newest` reads many bars at once
when it can (#3923). It reads them in blocks that double, because the newest bars often decide.

A window can read a band at many offsets, whose blocks overlap. So each value of the signal is
kept for the rest of the reading, and read once (#4549).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from typing import Any

from open_familyoffice.grammar.count_windows import newest
from open_familyoffice.rules.interpreter_context import Context, Node

BLOCK = 16  # the bars that the first block reads


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the numbers that a ``band`` names.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: The lines don't keep ``0 <= close < open``, or ``window`` is not a whole
            number of at least 1.
    """
    from open_familyoffice.rules.spec import SpecError

    start, end, window = (float(parameters[args[k]]) for k in ("open", "close", "window"))
    if not 0 <= end < start < math.inf:
        raise SpecError(f"{where}.band: close must be at least 0 and below open")
    if not (window.is_integer() and window >= 1):
        raise SpecError(f"{where}.band.window: a whole number, at least 1")


def state(
    args: Mapping[str, Any], ctx: Context, back: int, read: Callable[[Node, Context, int], float]
) -> float:
    """The side that a band holds, ``back`` bars before the last.

    The long side opens when the signal is above ``open``, and closes when it is at or below
    ``close``. The short side is the mirror image. The newest value's sign gives the only side
    that can be open, because the other side closed at that bar at the latest.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset.
        read: The interpreter's ``value``, which raises ``Short`` when the signal has no value
            at a bar that the search reads.

    Returns:
        1.0 when the long side is open, -1.0 when the short side is, else 0.0. It is 0.0 too
        when no bar of the last ``window`` is past the opening line.
    """
    start, end = ctx.number(args["open"]), ctx.number(args["close"])
    side = 0.0  # pragma: no mutate, equivalent: any false value is replaced at the first bar
    window = int(ctx.number(args["window"]))
    # The signal by offset, kept in this reading only. A node has one signal for each ticker,
    # clock and time of reading. The entry keeps its node, so no other node gets the node's id.
    key: Any = (id(args["of"]), ctx.ticker, ctx.on_bars, ctx.asof)
    known: dict[int, float] = ctx.arrays.setdefault(key, (args["of"], {}))[1]
    asked = 0
    for k in range(window):
        at = back + k
        # A block that came back short means that arrays can't read the bars after it.
        if k == asked:
            asked = min(window, max(BLOCK, 2 * k))
            wanted = range(at, back + asked)
            fresh = next((j for j, o in enumerate(wanted) if o in known), len(wanted))
            got = newest(args["of"], fresh, ctx, at)
            known.update(enumerate(got, at))
            if len(got) < fresh:
                asked = 0  # pragma: no mutate, equivalent: any value but a later k
        if at not in known:
            known[at] = read(args["of"], ctx, at)
        signal = known[at]
        side = side or math.copysign(1.0, signal)  # the newest value's sign, kept from then on
        level = side * signal
        if level > start:
            return side
        # The signal was at the closing line after any opening before this bar.
        if level <= end:
            return 0.0
    return 0.0
