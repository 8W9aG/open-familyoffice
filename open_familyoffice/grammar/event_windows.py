"""The ``before``, ``after`` and ``during`` operators: whether an event falls near a bar (#644).

A rule reads them at each of the ticker's bars with a close. For ``before`` and ``after``, the
reference time at the newest bar is ``now``, the time that the rule acts. At an earlier bar it is
that bar's time, which for a daily bar is the start of its day.

``during`` reads the same span at every offset: from the close of the bar before to the bar's own
close. So it marks the one bar whose return holds the event, also after a weekend. ``hours`` is
the length of a bar, because a bar's time is its start: 24 for daily bars and 1 for hourly ones.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice.rules.bartime import event_stamps, in_window
from open_familyoffice.rules.interpreter_context import CLOSE, Short
from open_familyoffice.rules.tracks import _extend_track

if TYPE_CHECKING:
    from open_familyoffice.rules.interpreter_context import Context


def event_window(op: str, args: Mapping[str, Any], ctx: Context, back: int) -> float:
    """Whether an event falls in the operator's window at the bar ``back`` bars ago (#644).

    Args:
        op: One of :data:`spec.EVENT_WINDOWS`.
        args: The operator's fields.
        ctx: The reading.
        back: The offset in price bars of ``ctx.ticker`` when nonzero.

    Returns:
        1.0 when an event falls in the window, else 0.0.

    Raises:
        Short: No reference time can be read at ``back``. For ``during``, also when the bar has no
            bar before it.
    """
    span = ctx.number(args["hours"])
    if op == "during":
        stamps = ctx.priced_stamps()
        if back + 1 >= len(stamps):
            raise Short
        start, prior = stamps[-1 - back], stamps[-2 - back]
        ref = datetime.fromtimestamp(start, UTC) + timedelta(hours=span)
        span = (start - prior) / 3600.0
    elif back == 0 and ctx.now is not None:
        ref = ctx.now
    else:
        priced = [b for b in ctx.data.ticker(ctx.ticker) if CLOSE in b.values]
        if back >= len(priced):
            raise Short
        ref = datetime.fromisoformat(priced[-1 - back].time)
    # The tag only keeps the key apart from a series' 3-part key: any other tag does the same.
    key = ("event", args["dataset"], args["symbol"], args.get("field") or "")  # pragma: no mutate
    if key not in ctx.stamps:
        bars = ctx._series_bars(args["dataset"], args["symbol"])
        fld = args.get("field")
        ctx.stamps[key] = _extend_track(ctx.history, key, bars, lambda bs: event_stamps(bs, fld))
    return float(in_window(ctx.stamps[key], ref, span, after=op != "before"))
