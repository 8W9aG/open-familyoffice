"""Incremental reading context and series cache for the rule interpreter (#1036).

Tracks each input's values across a rule's rebalances; a feed grown in place extracts its tail.

Each node has a clock (:func:`clock_of`, #1074). Inside a node that reads the ticker's bars, an
offset counts those bars. A ``series`` is read on them: at each bar, the last value that was
visible then (:meth:`Context.aligned`). A node that reads only series keeps each series' own
index. Read at an earlier bar, it sees only the values visible at that bar.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from typing import Any

import numpy as np

from open_familyoffice import cup_reads, dcf_reads, emotion_reads, fxcarry, greenwald, pair_reads
from open_familyoffice import wikipedia as wikipedia
from open_familyoffice.bartime import acting, event_stamps, hours, in_window, month_days, weekend
from open_familyoffice.cot import DATASET as COT_DATASET
from open_familyoffice.data.markets.actions import DIVIDEND, total_index
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.feed import Readings as Feed
from open_familyoffice.overnight import reads as nights
from open_familyoffice.spec import (
    EVENT_WINDOWS,
    GRAMMAR,
    MONTH_DAYS,
    PERIODS,
    VOLUMES,
    Parameters,
)
from open_familyoffice.store import KNOWN
from open_familyoffice.tracks import _extend_track as _extend_track
from open_familyoffice.tracks import _Track as _Track

CLOSE, VALUE = "Close", "value"  # the fields that price and series read by default
VOLUME = "Volume"  # the bar's field that volume reads
# The inputs that read one value at each of the ticker's bars with a close (#1074, #1188).
BAR_INPUTS = ("price", "volume", "clock", *MONTH_DAYS, "insider", "copied", "followed", "views", "carry",
              "since", "ticker", *EVENT_WINDOWS, "emotion", "cup", "regime", "calm",
              *nights.INPUTS)  # fmt: skip
INPUTS = ("series", "filed", "text", "cot", "earnings", "greenwald", "narrative", "piotroski",
          "member", *(op for op in BAR_INPUTS if op not in EVENT_WINDOWS))  # fmt: skip
# Seconds after its time, the day's end, that a views bar with no known release is public.
VIEWS_LATE = BACKFILL[wikipedia.DATASET].total_seconds()
BARS, OWN = "bars", "series"  # the clocks of a node (clock_of). "" is a node with no input.
Node = Mapping[str, Any]
_EXTRA_FIELDS = {"filed": ("field", VALUE), "insider": ("field", VALUE), "text": ("field", VALUE),
                 "earnings": ("field", VALUE), "member": ("index", "member"),
                 "since": ("event", "days")}  # fmt: skip


class Short(Exception):  # noqa: N818 (not an error: a value can't be read yet)
    """A node has no value at this time: too few bars, or a division by zero."""


def clock_of(n: Node, seen: dict[int, tuple[Node, str]]) -> str:
    """The clock of a node: :data:`BARS`, :data:`OWN` or "" (#1074).

    A node that reads a bar input anywhere below it (:data:`BAR_INPUTS`) counts the ticker's
    bars. Else a node that reads a ``series`` counts that series' own values. Else, as for
    ``value`` or ``filed``, the node has no clock of its own.

    Args:
        n: The node, checked by :func:`spec.node`.
        seen: The clocks found already, by the node's id. Each entry keeps its node, so the
            id of a freed node that comes back for another node is not trusted.

    Returns:
        The clock.

    Examples:
        >>> cpi = {"series": {"dataset": "fred", "symbol": "CPIAUCSL"}}
        >>> clock_of({"ratio": {"a": {"price": {}}, "b": cpi}}, {})
        'bars'
        >>> clock_of({"lag": {"of": cpi, "bars": "n"}}, {})
        'series'
        >>> clock_of({"value": {"name": "n"}}, {})
        ''
    """
    hit = seen.get(id(n))  # pragma: no mutate, equivalent: a miss works the clock out again
    if hit is not None and hit[0] is n:
        return hit[1]
    [(op, args)] = n.items()
    args = args or {}
    if op in BAR_INPUTS or op in PERIODS:  # a block reads the dates of the ticker's bars
        out = BARS
    elif op in ("series", "cot"):
        out = OWN
    else:
        # Any other node takes its clock from its children, in the fields that hold nodes.
        kids: list[Node] = []
        for raw, kind in GRAMMAR[op].items():
            name = raw.rstrip("?")  # pragma: no mutate, equivalent: no field name ends in X
            if (child := args.get(name)) is not None:  # an optional field may be absent (#2533)
                kids += [child] if kind == "node" else child if kind == "nodes" else []
        clocks = {clock_of(k, seen) for k in kids}
        out = BARS if BARS in clocks else OWN if OWN in clocks else ""
    seen[id(n)] = (n, out)
    return out


@dataclass
class Context:
    """One reading of a rule: the data, the ticker, the parameters and the series read."""

    data: Feed
    tickers: Sequence[str]
    parameters: Parameters
    ticker: str = ""
    now: datetime | None = None
    cache: dict[tuple[str, ...], list[float]] = field(default_factory=dict)
    stamps: dict[tuple[str, ...], list[float]] = field(default_factory=dict)
    history: dict[tuple[str, ...], _Track] = field(default_factory=dict)
    series_index: dict[tuple[str, str], Any] | None = None
    # The read node's clock (#1074): on_bars counts the ticker's bars, asof is an earlier bar.
    on_bars: bool = False
    asof: float | None = None
    clocks: dict[int, tuple[Node, str]] = field(default_factory=dict)
    arrays: dict[tuple[str, ...], Any] = field(default_factory=dict)

    def number(self, name: str) -> float:
        """A parameter's value.

        Args:
            name: Its name.

        Returns:
            Its value, as a float.
        """
        return float(self.parameters[name])

    def _series_bars(self, dataset: str, symbol: str) -> Sequence[Any]:
        """Look up a dataset/symbol's bars in O(1) after indexing ``data.series`` once.

        Args:
            dataset: Dataset name.
            symbol: Symbol name.

        Returns:
            The bars, or an empty tuple when absent.
        """
        if self.series_index is None:
            index: dict[tuple[str, str], Any] = {}
            for src in self.data.series:
                index.setdefault((src.dataset, src.symbol), src)
            self.series_index = index
        src = self.series_index.get((dataset, symbol))
        return self.data.series[src] if src is not None else ()

    def bar_stamps(self, ticker: str) -> list[float]:
        """POSIX timestamps of ``ticker``'s bars, cached incrementally across reads.

        Args:
            ticker: The ticker id.

        Returns:
            Sorted POSIX timestamps, oldest first.
        """
        return _extend_track(
            self.history,
            (ticker,),
            self.data.ticker(ticker),
            lambda bs: [datetime.fromisoformat(b.time).timestamp() for b in bs],
        )

    def priced_stamps(self) -> list[float]:
        """POSIX times of the ticker's bars with a close: the bars that ``price`` reads.

        Returns:
            The times, oldest first.
        """
        return _extend_track(
            self.history,
            (self.ticker, CLOSE, "stamps"),  # pragma: no mutate, equivalent: any other key rebuilds
            self.data.ticker(self.ticker),
            lambda bs: [
                datetime.fromisoformat(b.time).timestamp() for b in bs if CLOSE in b.values
            ],
        )

    def cutoff(self, back: int) -> float:
        """The time of the reading at ``back`` of the ticker's bars: what was visible then.

        Offset 0 is now, so the newest bar sees all that ``data`` holds. An earlier bar sees
        what was visible at its own time. A daily bar's time is the start of its day, so a
        value is never read before it was visible.

        Args:
            back: The offset, in the ticker's bars with a close.

        Returns:
            The time, in seconds since 1970: infinite at offset 0 when the reading has no ``now``.

        Raises:
            Short: The ticker has no bar at ``back``.
        """
        if back == 0:
            return math.inf if self.now is None else self.now.timestamp()
        stamps = self.priced_stamps()
        if back >= len(stamps):
            raise Short
        return stamps[-1 - back]

    def _released(self, args: Mapping[str, Any], late: float = 0.0) -> np.ndarray:
        """When each value of a series became visible, as a running maximum (#1074).

        A value is visible from its first visibility (``data.released``). A reader that
        doesn't know uses the bar's :data:`store.KNOWN`, or else the bar's own time plus
        ``late``. The running maximum makes "visible by a time" a prefix of the values. So a
        value never counts before a value ahead of it in the series.

        Args:
            args: The ``series`` input's fields.
            late: Seconds after its own time that a bar with no known release became public.

        Returns:
            One time for each value of :meth:`values`, in seconds since 1970, never falling.
        """
        dataset, symbol, fld = args["dataset"], args["symbol"], args.get("field", VALUE)
        key = (dataset, symbol, fld, "released", str(late))
        got = self.arrays.get(key)  # pragma: no mutate, equivalent: a miss works it out again
        if got is not None:
            return got  # type: ignore[no-any-return]
        reader = getattr(self.data, "released", None)
        first: Mapping[float, float] = reader(dataset, symbol) if reader else {}

        def extract(bs: Sequence[Any]) -> list[float]:
            """Each bar's first visibility, for the bars that have the field.

            Args:
                bs: The bars.

            Returns:
                The times, in seconds since 1970.
            """
            out = []
            for b in bs:
                if fld in b.values:
                    t = datetime.fromisoformat(b.time).timestamp()
                    out.append(first.get(t, b.values.get(KNOWN, t + late)))
            return out

        raw = _extend_track(self.history, key, self._series_bars(dataset, symbol), extract)
        got = np.maximum.accumulate(np.asarray(raw))
        self.arrays[key] = got
        return got

    def aligned(self, args: Mapping[str, Any], late: float = 0.0) -> list[float]:
        """A series on the ticker's bars with a close: at each, the last value visible then.

        The newest bar reads at now, and each earlier bar at its own time (:meth:`cutoff`).
        A value is the series' value as ``data`` holds it now, so a later revision shows, as
        a later split shows in the prices. The bars before the series' first visible value
        are left out, so the list can be shorter than the bars.

        Args:
            args: The ``series`` input's fields.
            late: As in :meth:`_released`.

        Returns:
            The values, oldest first. The last one is at the ticker's newest bar.
        """
        mark = "bars"  # pragma: no mutate, equivalent: the key is unique either way
        fld = args.get("field", VALUE)  # pragma: no mutate, equivalent: one key for no field
        key = (args["dataset"], args["symbol"], fld, mark, self.ticker, str(late))
        got = self.cache.get(key)  # pragma: no mutate, equivalent: a miss works it out again
        if got is not None:
            return got
        xs = self.values("series", args)
        out: list[float] = []
        if xs and (stamps := np.array(self.priced_stamps())).size:
            seen = self._released(args, late)
            stamps[-1] = max(stamps[-1], self.cutoff(0))
            idx = np.searchsorted(seen, stamps, side="right")
            # idx never falls, so the bars with no visible value yet are a prefix.
            start = int(np.searchsorted(idx, 0, side="right"))
            out = np.array(xs)[idx[start:] - 1].tolist()
        self.cache[key] = out  # pragma: no mutate, equivalent: a miss works the list out again
        return out

    def views(self) -> list[float]:
        """The daily views of the ticker's Wikipedia article, on its bars (#1334).

        The ticker names its article in its ``wikipedia`` field (``data.article``). The views
        are the ``wikipedia-pageviews`` series of that title, read as :meth:`aligned` reads a
        ``series``. So at each bar, the value is the last day's views visible then. A day's
        bar sits at the end of its UTC day, and it is public a day later (#964).

        Returns:
            The values, oldest first, or none when the ticker names no article.
        """
        title = self.data.article(self.ticker)
        if title is None:
            return []
        args = {"dataset": wikipedia.DATASET, "symbol": title, "field": wikipedia.VIEWS}
        return self.aligned(args, VIEWS_LATE)

    def input(self, op: str, args: Mapping[str, Any]) -> tuple[list[float], int]:
        """An input's values on the clock of the reading, and how many of them it may see.

        Args:
            op: One of :data:`INPUTS`.
            args: The input's fields.

        Returns:
            The values, oldest first, and the visible count. On the ticker's bars, ``series``
            is :meth:`aligned`. At ``asof``, only the values visible then count.
        """
        if op == "ticker":  # another ticker's close, on this ticker's bars (#1188)
            return pair_reads.aligned(self, args["id"])
        if op == "cot":  # the ticker's own CFTC COT report, read as a series
            args = {"dataset": COT_DATASET, "symbol": f"{args['report']}.{self.ticker}",
                    "field": args["field"]}  # fmt: skip
            op = "series"
        if op in ("views", "carry", "emotion", "cup", "greenwald", "narrative", "piotroski",
                  "regime", "calm", "copied", "followed", *nights.INPUTS):  # fmt: skip
            from open_familyoffice import piotroski_reads, regimes
            from open_familyoffice.grammar import copy_reads, filer_reads

            xs = (self.views() if op == "views" else fxcarry.on_bars(self) if op == "carry"
                  else cup_reads.on_bars(self, args["field"]) if op == "cup"
                  else greenwald.read(self, args) if op == "greenwald"
                  else dcf_reads.read(self, args) if op == "narrative"
                  else piotroski_reads.read(self, args) if op == "piotroski"
                  else emotion_reads.on_bars(self, args["name"]) if op == "emotion"
                  else (copy_reads if op == "copied" else filer_reads).on_bars(self, args)
                  if op in ("copied", "followed")
                  else nights.read(self, op, args) if op in nights.INPUTS
                  else regimes.reads.on_bars(self, op, args["model"]))  # fmt: skip
            return xs, len(xs)
        if op == "series" and self.on_bars:
            xs = self.aligned(args)
            return xs, len(xs)
        xs = self.values(op, args)
        if op == "series" and self.asof is not None:
            return xs, int(np.searchsorted(self._released(args), self.asof, side="right"))
        return xs, len(xs)

    def _extract_input(
        self, op: str, args: Mapping[str, Any], key: tuple[str, ...]
    ) -> tuple[Sequence[Any], Callable[[Sequence[Any]], list[float]]]:
        """Resolve an input node's bar sequence and per-slice extractor.

        Args:
            op: Input operator name.
            args: Input operator fields.
            key: Precomputed cache key for this input.

        Returns:
            Tuple of ``(bars, extract)``.
        """
        if op in _EXTRA_FIELDS:  # ticker's own extra series
            name, fld = _EXTRA_FIELDS[op]
            bars: Sequence[Any] = getattr(self.data, op)(self.ticker, args[name])
            return bars, lambda bs: [float(b.values[fld]) for b in bs if fld in b.values]
        if op == "clock":
            zone = key[2]
            return (
                self.data.ticker(self.ticker),
                lambda bs: [hours(b.time, zone) for b in bs if CLOSE in b.values],
            )
        if op in MONTH_DAYS:
            weekdays, end = key[3] == "weekdays", op == "month_end"
            return (
                self.data.ticker(self.ticker),
                lambda bs: [
                    month_days(b.time, weekdays=weekdays, end=end) for b in bs if CLOSE in b.values
                ],
            )
        if op == "volume":
            return self.data.ticker(self.ticker), lambda bs: _volumes(bs, key[2] == "quote")
        if op == "price":
            weekdays = key[2] == "True"
            return (
                self.data.ticker(self.ticker),
                (lambda bs: [float(b.values[CLOSE]) for b in bs
                             if CLOSE in b.values and not weekend(b.time)]) if weekdays
                else (lambda bs: [float(b.values[CLOSE]) for b in bs if CLOSE in b.values]),
            )  # fmt: skip
        fld = key[2]
        return (
            self._series_bars(key[0], key[1]),
            lambda bs: [float(b.values[fld]) for b in bs if fld in b.values],
        )

    def _reinvested(self, args: Mapping[str, Any]) -> list[float]:
        """``price`` with its dividends reinvested on their ex-dates, bar for bar (#1251).

        Args:
            args: The input's fields, with ``dividends: reinvested`` and maybe ``days``.

        Returns:
            The ticker's total-return levels (:func:`actions.total_index`), oldest first.
        """
        days = {k: v for k, v in args.items() if k == "days"}
        closes = self.values("price", days)
        key = (self.ticker, DIVIDEND, str(days.get("days") == "weekdays"))
        bars, _ = self._extract_input("price", days, key)  # the bars the closes come from
        dividends = _extend_track(self.history, key, bars, lambda bs: [
            float(b.values.get(DIVIDEND, 0.0)) for b in bs
            if CLOSE in b.values and (key[2] == "False" or not weekend(b.time))])  # fmt: skip
        held = self.history.get(("total", *key))  # the levels so far, kept across rebalances
        earlier = held.values if held is not None and held.bars is closes else None
        levels = total_index(closes, dividends, earlier)
        # The index keeps no count of bars seen: only its closes' identity tells it to extend.
        self.history[("total", *key)] = _Track(
            closes, len(closes), None, None, levels
        )  # pragma: no mutate, equivalent
        return levels

    def values(self, op: str, args: Mapping[str, Any]) -> list[float]:
        """An input's values, oldest first.

        Args:
            op: One of :data:`INPUTS`.
            args: The input's fields.

        Returns:
            The values of the bars that have the field. A clock, ``month_start`` and
            ``month_end`` read the ticker's bars that have a close, as ``price`` does with every
            day, so they line up with it bar for bar.
            ``price`` with ``days: weekdays`` leaves out the weekend's bars. At each bar, a
            clock reads the start of the next bar. At the newest bar, it reads the start of the
            bar that the rule acts on now (:func:`bartime.acting`).
        """
        if op == "price" and (args or {}).get("dividends") == "reinvested":
            return self._reinvested(args)
        if op == "price":
            key: tuple[str, ...] = (self.ticker, CLOSE, str((args or {}).get("days") == "weekdays"))
        elif op == "volume":
            key = (self.ticker, VOLUME, (args or {}).get("units", VOLUMES[0]))
        elif op == "series":
            key = (args["dataset"], args["symbol"], args.get("field", VALUE))
        elif op == "clock":
            key = (self.ticker, CLOSE, args["zone"])
        elif op in MONTH_DAYS:
            key = (self.ticker, CLOSE, op, args["days"])
        else:
            key = (self.ticker, op, args[_EXTRA_FIELDS[op][0]])
        cached = self.cache.get(key)  # pragma: no mutate, equivalent: a miss reads the history
        if cached is not None:
            return cached
        bars, extract = self._extract_input(op, args, key)
        vals = _extend_track(self.history, key, bars, extract)
        if op == "clock" and vals:
            # Each bar reads the bar that the rule acted on while it was the newest (#1235).
            newest = datetime.fromtimestamp(self.priced_stamps()[-1], UTC)
            vals = [*vals[1:], hours(acting(newest, self.now).isoformat(), key[2])]
        self.cache[key] = vals  # pragma: no mutate, equivalent: a miss works the list out again
        return vals


def _volumes(bars: Sequence[Any], quote: bool) -> list[float]:
    """Each bar's traded volume, for each bar with a close, as ``price`` reads them.

    Args:
        bars: The ticker's bars.
        quote: True to give each volume's value at the bar's close, in the quote currency.
            False to give the units traded.

    Returns:
        One value for each bar with a close. It is NaN for a bar with no volume, as
        ``log_range`` is for a bar with no range.
    """
    out = []
    for b in bars:
        if CLOSE in b.values:
            units = b.values.get(VOLUME)
            out.append(math.nan if units is None
                       else float(units) * (float(b.values[CLOSE]) if quote else 1.0))  # fmt: skip
    return out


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
    key = ("event", args["dataset"], args["symbol"], args.get("field") or "")
    if key not in ctx.stamps:
        bars = ctx._series_bars(args["dataset"], args["symbol"])
        fld = args.get("field")
        ctx.stamps[key] = _extend_track(ctx.history, key, bars, lambda bs: event_stamps(bs, fld))
    return float(in_window(ctx.stamps[key], ref, ctx.number(args["hours"]), after=op == "after"))


def _clocked(n: Node, op: str, ctx: Context, back: int) -> tuple[Context, int]:
    """The reading and the offset on the clock of ``n`` (#1074).

    A node that reads the ticker's bars puts the reading on them. A series-only node below
    such a node goes back to its series' own values. It reads at offset 0, with only the
    values visible at the bar's time (:meth:`Context.cutoff`). At offset 0 that is now, so
    nothing changes there. A ``series`` input itself stays on the bars (:meth:`Context.aligned`).
    :meth:`Context.cutoff` raises :class:`Short` when the ticker has no bar at ``back``.

    Args:
        n: The node.
        op: Its operator.
        ctx: The reading.
        back: The offset, on the clock of the node's parent.

    Returns:
        The reading and the offset for ``n``.
    """
    clock = clock_of(n, ctx.clocks)
    if not ctx.on_bars:
        return (replace(ctx, on_bars=True), back) if clock == BARS else (ctx, back)
    if clock == OWN and op not in ("series", "cot"):  # pragma: no mutate, equivalent: shortcut
        return replace(ctx, on_bars=False, asof=ctx.cutoff(back) if back else None), 0
    return ctx, back
