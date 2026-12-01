"""Incremental reading context and series cache for the rule interpreter (#1036).

Tracks each input's extracted values across forward rebalances of a rule. When the feed
appends bars in place to the same view list, only the new tail is extracted.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from open_familyoffice.bartime import event_stamps, hours, in_window, weekend
from open_familyoffice.feed import Readings as Feed
from open_familyoffice.spec import Parameters

CLOSE, VALUE = "Close", "value"  # the fields that price and series read by default
INPUTS = ("price", "series", "clock", "filed", "insider", "earnings", "member", "since")
Node = Mapping[str, Any]
_EXTRA_FIELDS = {
    "filed": ("field", VALUE),
    "insider": ("field", VALUE),
    "earnings": ("field", VALUE),
    "member": ("index", "member"),
    "since": ("event", "days"),
}


class Short(Exception):  # noqa: N818 (not an error: a value can't be read yet)
    """A node has no value at this time: too few bars, or a division by zero."""


@dataclass
class _Track:
    """Incrementally extracted values for one input series across forward reads (#1036)."""

    bars: Any
    seen: int
    first: Any
    last: Any
    values: list[float]


def _extend_track(
    history: dict[tuple[str, ...], _Track],
    key: tuple[str, ...],
    bars: Sequence[Any],
    extract: Callable[[Sequence[Any]], list[float]],
) -> list[float]:
    """Append newly arrived bars to a cached extraction, rebuilding if the view reset (#1036).

    Args:
        history: Persistent cache shared across forward rebalances of one rule.
        key: Unique key for the input series and extraction mode.
        bars: Current read-only bar sequence from the feed.
        extract: Function extracting floats from a slice of bars.

    Returns:
        Full list of extracted values, oldest first.
    """
    track = history.get(key)
    n = len(bars)
    # Reuse prefix when the feed appended in place to the same view list without rebuilding.
    if (
        track is not None
        and bars is track.bars
        and n >= track.seen
        and (track.seen == 0 or (bars[0] is track.first and bars[track.seen - 1] is track.last))
    ):
        if n > track.seen:
            track.values.extend(extract(bars[track.seen :]))
            track.seen = n
            track.first = bars[0]
            track.last = bars[-1]
        return track.values
    vals = extract(bars)
    history[key] = _Track(bars, n, bars[0] if n else None, bars[-1] if n else None, vals)
    return vals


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
        if op == "price":
            weekdays = key[2] == "True"
            return (
                self.data.ticker(self.ticker),
                (
                    (
                        lambda bs: [
                            float(b.values[CLOSE])
                            for b in bs
                            if CLOSE in b.values and not weekend(b.time)
                        ]
                    )
                    if weekdays
                    else (lambda bs: [float(b.values[CLOSE]) for b in bs if CLOSE in b.values])
                ),
            )
        fld = key[2]
        return (
            self._series_bars(key[0], key[1]),
            lambda bs: [float(b.values[fld]) for b in bs if fld in b.values],
        )

    def values(self, op: str, args: Mapping[str, Any]) -> list[float]:
        """An input's values, oldest first.

        Args:
            op: "price", "series", "clock", "filed", "insider", "member" or "since".
            args: The input's fields.

        Returns:
            The values of the bars that have the field. A clock reads the ticker's bars that
            have a close, as ``price`` does with every day, so the two line up bar for bar.
            ``price`` with ``days: weekdays`` leaves out the weekend's bars.
        """
        if op == "price":
            key: tuple[str, ...] = (self.ticker, CLOSE, str((args or {}).get("days") == "weekdays"))
        elif op == "series":
            key = (args["dataset"], args["symbol"], args.get("field", VALUE))
        elif op == "clock":
            key = (self.ticker, CLOSE, args["zone"])
        else:
            key = (self.ticker, op, args[_EXTRA_FIELDS[op][0]])
        cached = self.cache.get(key)
        if cached is not None:
            return cached
        bars, extract = self._extract_input(op, args, key)
        vals = _extend_track(self.history, key, bars, extract)
        self.cache[key] = vals
        return vals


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
