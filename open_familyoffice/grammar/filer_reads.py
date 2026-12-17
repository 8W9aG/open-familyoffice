"""The ``followed`` input: the positions that the chosen 13F filers opened and closed (#3391).

A copy-trading rule follows the fund managers who did well before. A filer's record here is
each position that it opened or closed in any ticker of the rule. The positions come from
``sec-13f-filers`` (:mod:`open_familyoffice.data.markets.filer_holdings`). Such a position is
an *event*. It is
signed +1 when opened and -1 when closed. Its outcome is the signed return of the ticker over
``hold`` bars. The return starts at the close of the first bar at which the filing was public.
An outcome counts only from the bar at which it ends, so no choice reads a later price.

A filer opens or closes one stock only a few times. So its record pools its events in every
ticker of the rule. ``copied`` (:mod:`copy_reads`) is different: it ranks an insider on the
trades in one company only. The skill and the eligible filers are those of ``copied``. So are
the two ways to choose them, ``skill`` and ``hash`` (:func:`copy_reads.chosen`).

At each bar, the value counts the chosen filers whose report was made public at that bar. Each
filer that opened a position adds 1, and each that closed one takes 1 away. A filer whose
events of one bar cancel, as when the ticker's CUSIP changed between two reports, counts 0. An
event made public before the ticker's first bar with a close is left out. The newest bar also
takes the events made public after it, up to the reading's time, as ``series`` does.

The records are pooled, so the bars of all tickers are read in time order. At one time, the
outcomes that end then come first, in every ticker, and the values come after. A backtest reads
the rule again at each rebalance, on a feed that only grows. So the records are kept, and a
reading works out only the bars that came since the last one.
"""

from __future__ import annotations

import heapq
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

from open_familyoffice.data.markets.filer_holdings import DATASET, FILER, SIGN
from open_familyoffice.grammar.copy_reads import CLOSE, Record, chosen
from open_familyoffice.store import KNOWN
from open_familyoffice.tracks import _extend_track
from open_familyoffice.units import Source

EMPTY: tuple[Any, ...] = ()  # the bars of a CUSIP that the feed lacks: one object, kept


@dataclass
class Lane:
    """One ticker's bars and events, worked out up to the bars that a reading has seen."""

    stamps: Any  # the list of the ticker's bar times, which grows in place
    closes: Any  # the list of its closes, one for each stamp
    parts: tuple[Any, ...]  # the list of the bars of each of its CUSIPs
    seen: list[int]  # how many bars of each part are placed on bars, or left out
    done: int = 0  # how many bars are worked out
    values: list[float] = field(default_factory=list)  # each bar worked out's value
    # Each worked-out bar's events, by filer: the net sign.
    at: dict[int, dict[int, float]] = field(default_factory=dict)


@dataclass
class Ledger:
    """The lanes of all tickers of the rule, and each filer's record across them."""

    lanes: dict[str, Lane] = field(default_factory=dict)
    records: dict[int, Record] = field(default_factory=dict)
    picked: set[int] | None = None  # the chosen filers, or None once an outcome came
    # The feed and the time of the reading that the ledger last worked out. The other tickers
    # of the same reading then find it done, and don't check each lane again.
    data: Any = None
    now: Any = None


def _events(lane: Lane, upto: float, first: bool) -> dict[int, float]:
    """Take the events made public by ``upto`` from each of a lane's parts.

    Args:
        lane: The ticker's lane.
        upto: The time of the bar.
        first: Whether the bar is the ticker's first: the events before it are left out.

    Returns:
        The net sign of each filer's events.
    """
    out: dict[int, float] = {}
    for i, part in enumerate(lane.parts):
        while lane.seen[i] < len(part) and part[lane.seen[i]].values[KNOWN] <= upto:
            bar = part[lane.seen[i]]
            lane.seen[i] += 1
            if first and bar.values[KNOWN] < upto:
                continue
            filer = int(bar.values[FILER])
            out[filer] = out.get(filer, 0.0) + bar.values[SIGN]
    return out


def _count(ledger: Ledger, events: Mapping[int, float], pick: str, least: int,
           share: float) -> float:  # fmt: skip
    """The chosen filers that opened a position, less those that closed one.

    Args:
        ledger: The ledger, with its records as of the bar.
        events: The bar's events: each filer's net sign.
        pick: One of :data:`copy_reads.PICKS`.
        least: The fewest outcomes of an eligible filer.
        share: The share to choose.

    Returns:
        The net count.
    """
    if not any(events.values()):
        return 0.0
    if ledger.picked is None:
        ledger.picked = chosen(ledger.records, pick, least, share)
    return sum(max(-1.0, min(1.0, net)) for f, net in events.items() if f in ledger.picked)


def _lane(ctx: Any, ticker: str) -> tuple[Any, Any, tuple[Any, ...]]:
    """A ticker's bar times, closes and CUSIP series, as the feed holds them now.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        ticker: The ticker.

    Returns:
        The times and closes of its bars with a close, and the bars of each of its CUSIPs.
    """
    from open_familyoffice.strategies.own import _parts

    mine = replace(ctx, ticker=ticker)
    closes = _extend_track(
        ctx.history,
        # pragma: no mutate, equivalent: any key but the stamps' own works too
        (ticker, CLOSE, "closes"),  # pragma: no mutate
        ctx.data.ticker(ticker),
        lambda bs: [float(b.values[CLOSE]) for b in bs if CLOSE in b.values],
    )
    symbols = _parts(ctx.data.registry, ticker, DATASET)
    parts = tuple(ctx.data.series.get(Source(DATASET, s), EMPTY) for s in symbols)
    return mine.priced_stamps(), closes, parts


def ledger(ctx: Any, args: Mapping[str, Any]) -> Ledger:
    """The ledger, extended to the bars of every ticker that came since the last reading.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        args: The ``followed`` node's fields.

    Returns:
        The ledger.
    """
    named = (str(args[k]) for k in ("pick", "least", "hold", "share"))
    # pragma: no mutate, equivalent: any other first part of the key works too
    key = ("followed", *named)  # pragma: no mutate
    kept: Ledger | None = ctx.history.get(key)
    if (kept is not None and kept.data is ctx.data and kept.now == ctx.now
            and ctx.ticker in kept.lanes):  # fmt: skip
        return kept
    tickers: Sequence[str] = sorted({*ctx.tickers, ctx.ticker} - {""})
    feeds = {t: _lane(ctx, t) for t in tickers}
    if kept is None or any(_moved(kept.lanes.get(t), *feeds[t]) for t in tickers):
        kept = Ledger()
        ctx.history[key] = kept
    for t in tickers:
        if t not in kept.lanes:
            stamps, closes, parts = feeds[t]
            kept.lanes[t] = Lane(stamps, closes, parts, [0] * len(parts))
    _advance(kept, args, ctx)
    kept.data, kept.now = ctx.data, ctx.now
    return kept


def _moved(lane: Lane | None, stamps: Any, closes: Any, parts: tuple[Any, ...]) -> bool:
    """Whether a lane no longer matches the feed, so the ledger must be built again.

    Args:
        lane: The ticker's lane, or None when it has none yet.
        stamps: The feed's bar times of the ticker.
        closes: Its closes.
        parts: The bars of each of its CUSIPs.

    Returns:
        True when the feed gave a new list, or fewer bars than the lane worked out.
    """
    if lane is None:
        return False
    same = lane.stamps is stamps and lane.closes is closes and len(parts) == len(lane.parts)
    return not (same and all(a is b for a, b in zip(parts, lane.parts, strict=False))
                and lane.done <= len(stamps))  # fmt: skip


def _advance(kept: Ledger, args: Mapping[str, Any], ctx: Any) -> None:
    """Work out each lane's new bars, in time order across the lanes.

    Args:
        kept: The ledger.
        args: The ``followed`` node's fields.
        ctx: The reading, for the parameters.
    """
    pick = args["pick"]
    least, hold = (int(ctx.number(args[k])) for k in ("least", "hold"))
    share = ctx.number(args["share"])
    heap = [(lane.stamps[lane.done], t) for t, lane in kept.lanes.items()
            if lane.done < len(lane.stamps)]  # fmt: skip
    heapq.heapify(heap)
    while heap:
        now = heap[0][0]
        group = []
        while heap and heap[0][0] == now:
            group.append(heapq.heappop(heap)[1])
        for t in group:  # the outcomes that end at this time, in every ticker
            lane = kept.lanes[t]
            j = lane.done
            if (start := j - hold) in lane.at:
                r = lane.closes[j] / lane.closes[start] - 1.0
                for filer, net in lane.at[start].items():
                    if net:
                        kept.records.setdefault(filer, Record()).add(r if net > 0 else -r)
                        kept.picked = None
        for t in group:  # then the values
            lane = kept.lanes[t]
            j = lane.done
            events = _events(lane, now, j == 0)
            if events:
                lane.at[j] = events
            lane.values.append(_count(kept, events, pick, least, share))
            lane.done = j + 1
            if lane.done < len(lane.stamps):
                heapq.heappush(heap, (lane.stamps[lane.done], t))


def on_bars(ctx: Any, args: Mapping[str, Any]) -> list[float]:
    """The ``followed`` values on the ticker's bars with a close, oldest first.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        args: The ``followed`` node's fields.

    Returns:
        One value per bar. The newest bar also counts the events made public after it, up to
        the reading's time.
    """
    kept = ledger(ctx, args)
    lane = kept.lanes[ctx.ticker]
    out = list(lane.values)
    if not out:
        return out
    late: dict[int, float] = {}
    now = ctx.cutoff(0)
    for i, part in enumerate(lane.parts):
        for bar in part[lane.seen[i] :]:
            if bar.values[KNOWN] > now:
                break
            filer = int(bar.values[FILER])
            late[filer] = late.get(filer, 0.0) + bar.values[SIGN]
    least = int(ctx.number(args["least"]))
    out[-1] += _count(kept, late, args["pick"], least, ctx.number(args["share"]))
    return out
