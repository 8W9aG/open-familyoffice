"""The ``before`` and ``after`` operators: whether an event falls near a bar (#644).

A rule reads them at each of the ticker's bars with a close. At the newest bar, the reference
time is ``now``, the time that the rule acts. At an earlier bar it is that bar's time.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.bartime import event_stamps, in_window
from open_familyoffice.interpreter_context import CLOSE, Short
from open_familyoffice.tracks import _extend_track

if TYPE_CHECKING:
    from open_familyoffice.interpreter_context import Context


def event_window(op: str, args: Mapping[str, Any], ctx: Context, back: int) -> float:
    """Whether an event falls within ``hours`` before or after the reference time (#644).

    Args:
        op: ``before`` or ``after``.
        args: The operator's fields.
        ctx: The reading.
        back: The offset in price bars of ``ctx.ticker`` when nonzero.

    Returns:
        1.0 when an event falls in the window, else 0.0.

    Raises:
        Short: No reference time can be read at ``back``.
    """
    if back == 0 and ctx.now is not None:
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
    return float(in_window(ctx.stamps[key], ref, ctx.number(args["hours"]), after=op == "after"))
