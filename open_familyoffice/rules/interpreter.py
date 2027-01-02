"""The interpreter of a strategy's rule (#612): it reads the nodes and sizes the book.

:mod:`open_familyoffice.rules.spec` checks a rule against the grammar. This module runs a checked
rule on the bars that a strategy may see. :func:`interpret` gives the ``targets(data, now)``
function that the harness and the tick call.

Each node reads its children at an offset of ``back`` bars. So ``lag`` and the crossings need
no state, and a node never reads a bar after the last one in ``data``. A ticker whose score or
condition has no value yet, from too few bars or a division by 0, is not held (:class:`Short`).

A bar is one of the node's clock (:func:`clock_of`, #1074). In a node that reads ``price``,
``back`` counts the ticker's bars with a close. A ``series`` there has, at each bar, its last
value visible then. A node that reads only series counts each series' own values. Read
at an earlier bar, it sees only the values visible at that bar's time. ``month_start`` and
``month_end`` read only each bar's date and the calendar (:func:`bartime.month_days`, #1203).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import date, datetime
from typing import Any

import numpy as np

from open_familyoffice.grammar import comps, listings, offerings, peer_groups, periods
from open_familyoffice.grammar.event_windows import event_window
from open_familyoffice.grammar.window_slices import SLICED, sliceable, sliced
from open_familyoffice.overnight import panel
from open_familyoffice.regimes import reads as regime_reads
from open_familyoffice.regimes.scale import scaled
from open_familyoffice.rules.bartime import per_year, per_year_stamps
from open_familyoffice.rules.change_moments import OPS, moment
from open_familyoffice.rules.interpreter_context import (
    CLOSE,
    INPUTS,
    OWN,
    VALUE,
    Context,
    Node,
    Short,
    _clocked,
    _Track,
    clock_of,
)
from open_familyoffice.rules.readings import Readings as Feed
from open_familyoffice.rules.spec import EVENT_WINDOWS, PAIRS, PERIODS, WINDOWED, Parameters
from open_familyoffice.sizing import band
from open_familyoffice.sizing.sprt import MIN_OBS, SPRTTracker
from open_familyoffice.sizing.weights import size as size

__all__ = [
    "CLOSE",
    "INPUTS",
    "VALUE",
    "Context",
    "Node",
    "Short",
    "clock_of",
    "interpret",
    "per_year",
    "size",
    "value",
]


# The operators whose own modules read them, each as read(args, ctx, back, value).
_DELEGATED: dict[str, Callable[[Mapping[str, Any], Context, int, Callable[..., float]], float]] = {
    "panel_forecast": panel.forecast, "band": band.state, "comps": comps.read,
    "kin": peer_groups.kin, "within": peer_groups.within, "offering": offerings.offering,
    "listing": listings.listing,
}  # fmt: skip


def _exp_log(op: str, x: float) -> float:
    """The natural exponential or log of a value.

    Args:
        op: ``exp`` or ``log``.
        x: The value.

    Returns:
        The result.

    Raises:
        Short: ``log`` of zero or less, which has no value (#2533).
    """
    if op == "exp":
        return math.exp(x)
    if x <= 0:
        raise Short
    return math.log(x)


def value(n: Node, ctx: Context, back: int = 0) -> float:
    """A node's value, ``back`` bars before the last.

    Args:
        n: The node.
        ctx: The reading.
        back: The offset, in bars of the node's clock (:func:`clock_of`).

    Returns:
        The value. A condition is 1.0 when true and 0.0 when false.

    Raises:
        Short: The node has no value then.
    """
    [(op, args)] = n.items()
    args = args or {}  # "price:" with no fields parses as None
    # A series input read through asof gives the same value as on the bars: op is a shortcut.
    ctx, back = _clocked(n, op, ctx, back)  # pragma: no mutate, equivalent: see the comment above
    # An input reads its own bars. Every other node reads its children at an offset.
    if op in ("regime", "calm"):
        return regime_reads.at(ctx, op, args["model"], back)
    if op in INPUTS:
        xs, end = ctx.input(op, args)
        if back >= end:
            raise Short
        return xs[end - 1 - back]
    if op == "value":
        return ctx.number(args["name"])
    if op == "lag":
        return value(args["of"], ctx, back + int(ctx.number(args["bars"])))
    if op in WINDOWED:
        return _windowed(op, args["of"], int(ctx.number(args["window"])), ctx, back)
    if op in PAIRS:
        return _pair(op, args["a"], args["b"], ctx, back)
    if op in EVENT_WINDOWS:
        return event_window(op, args, ctx, back)
    if op == "forecast":
        return _forecast(args, ctx, back)
    if op in _DELEGATED:
        return _DELEGATED[op](args, ctx, back, value)
    if op in PERIODS:
        return periods.read(op, args, ctx, back, value)
    if op in ("exp", "log"):
        return _exp_log(op, value(args["of"], ctx, back))
    # A condition is 1.0 or 0.0, so and, or and not read any nonzero value as true.
    if op in ("and", "or"):
        found = [value(child, ctx, back) != 0 for child in args["of"]]
        return float(all(found) if op == "and" else any(found))
    if op == "not":
        return float(value(args["of"], ctx, back) == 0)
    return _cross_section(op, args["of"], ctx, back)


def _sample_series(node: Node, ctx: Context, offsets: Sequence[int]) -> np.ndarray:
    """Evaluate ``node`` across ascending ``offsets`` without repeated input lookups (#1036).

    Args:
        node: Expression node.
        ctx: The reading.
        offsets: Non-empty ascending sequence of non-negative bar offsets.

    Returns:
        1-D float array matching ``[value(node, ctx, o) for o in offsets]``.

    Raises:
        Short: Any offset lacks data or divides by zero.
    """
    [(op, args)] = node.items()
    args = args or {}
    # Vectorize common forecast target/predictor shapes (inputs, return, difference).
    if op in INPUTS:
        xs, n = ctx.input(op, args)
        if offsets[-1] >= n:
            raise Short
        return np.array([xs[n - 1 - o] for o in offsets], dtype=float)
    # A series-only node on the ticker's bars changes clock, which value() does (#1074).
    if ctx.on_bars and clock_of(node, ctx.clocks) == OWN:
        return np.array([value(node, ctx, o) for o in offsets])
    if op == "return":
        w = int(ctx.number(args["window"]))
        den = _sample_series(args["of"], ctx, [o + w for o in offsets])
        if bool(np.any(den == 0.0)):
            raise Short
        out: np.ndarray = _sample_series(args["of"], ctx, offsets) / den - 1.0
        return out
    if op == "difference":
        diff: np.ndarray = _sample_series(args["a"], ctx, offsets) - _sample_series(
            args["b"], ctx, offsets
        )
        return diff
    return np.array([value(node, ctx, o) for o in offsets])


def _forecast(args: Mapping[str, Any], ctx: Context, back: int) -> float:
    """The forecast of ``y`` from ``x``, by OLS on ``window`` past samples only (#824).

    Sample k reads ``y`` at ``k·step`` bars back, and each ``x`` at ``ahead`` bars before
    that. So when ``y`` is a return over ``ahead`` bars, each pair is a past forecast and its
    outcome. The fit has an intercept. The forecast reads each ``x`` ``back`` bars back.

    Args:
        args: The forecast's fields.
        ctx: The reading.
        back: The offset.

    Returns:
        The forecast.

    Raises:
        Short: A sample or an input has no value yet.
    """
    window, ahead, step = (int(ctx.number(args[k])) for k in ("window", "ahead", "step"))
    y_offs = [back + k * step for k in range(window)]
    x_offs = [o + ahead for o in y_offs]
    ys = _sample_series(args["y"], ctx, y_offs)
    cols = [np.ones(window), *(_sample_series(x, ctx, x_offs) for x in args["x"])]
    beta = np.linalg.lstsq(np.column_stack(cols), ys, rcond=None)[0]
    return float(beta @ np.array([1.0, *(value(x, ctx, back) for x in args["x"])]))


def _window_slice(child: Node, count: int, ctx: Context, back: int) -> list[float]:
    """Read ``count`` consecutive values of ``child`` ending at ``back``, oldest first (#1036).

    Args:
        child: The child node.
        count: Number of consecutive values needed.
        ctx: The reading.
        back: Offset of the newest value.

    Returns:
        List of ``count`` values ordered oldest to newest.

    Raises:
        Short: Fewer than ``back + count`` bars are available.
    """
    [(c_op, c_args)] = child.items()
    # Direct inputs slice the cached series in C instead of running ``count`` recursive calls.
    if c_op in INPUTS:
        xs, n = ctx.input(c_op, c_args or {})
        end = n - back
        start = end - count
        if start < 0:
            raise Short
        return xs[start:end]
    if c_op in SLICED and sliceable(child, ctx):
        # A pair of bar inputs reads each input once, not once a bar (#1748).
        return sliced(child, count, ctx if ctx.on_bars else replace(ctx, on_bars=True), back)
    return [value(child, ctx, back + k) for k in range(count - 1, -1, -1)]


def _windowed(op: str, child: Node, window: int, ctx: Context, back: int) -> float:
    """A windowed operator over the child's last ``window`` bars.

    ``return`` is the change over the window. ``volatility`` is the standard deviation of the
    child's one-bar changes over the window, and ``downside`` their downside deviation at 0
    (#4907). ``skewness`` is their moment coefficient of skewness (#2029).
    ``efficiency`` is Kaufman's efficiency ratio (#1302).

    Args:
        op: One of :data:`WINDOWED`.
        child: The child node.
        window: The window, in bars, at least 1.
        ctx: The reading.
        back: The offset.

    Returns:
        The value.

    Raises:
        Short: Too few bars, a zero level, no spread, or a zero path length.
    """
    if op == "return":
        start = value(child, ctx, back + window)
        if start == 0:
            raise Short
        return value(child, ctx, back) / start - 1
    # Change operators read one bar more than the window, for the first change.
    if op in OPS:
        return moment(op, _window_slice(child, window + 1, ctx, back))
    xs = _window_slice(child, window, ctx, back)
    # A NaN, such as a bar with no volume, has no order, so these three would depend on where
    # it falls. They give NaN, as mean and sum do, and a comparison with NaN is false.
    if op in ("median", "min", "max") and any(math.isnan(x) for x in xs):
        return math.nan
    if op == "mean":
        return statistics.fmean(xs)
    if op == "min":
        return min(xs)
    if op == "max":
        return max(xs)
    if op == "sum":
        return sum(xs)
    if op == "median":
        return statistics.median(xs)
    if window <= 1:
        raise Short
    arr = np.asarray(xs)
    spread = float(np.std(arr, ddof=1))
    if spread == 0.0:
        raise Short
    return float((arr[-1] - float(np.mean(arr))) / spread)


def _pair(op: str, a: Node, b: Node, ctx: Context, back: int) -> float:
    """An operator on two nodes.

    Args:
        op: One of :data:`PAIRS`.
        a: The first node.
        b: The second node.
        ctx: The reading.
        back: The offset.

    Returns:
        The value.

    Raises:
        Short: A ratio's denominator is 0.
    """
    x, y = value(a, ctx, back), value(b, ctx, back)
    if op == "ratio":
        if y == 0:
            raise Short
        return x / y
    if op == "difference":
        return x - y
    compare: dict[str, Callable[[float, float], bool]] = {
        "gt": float.__gt__, "lt": float.__lt__, "ge": float.__ge__, "le": float.__le__,
        "crosses_above": float.__gt__, "crosses_below": float.__lt__,
    }  # fmt: skip
    now = compare[op](x, y)
    if op.startswith("crosses"):
        return float(now and not compare[op](value(a, ctx, back + 1), value(b, ctx, back + 1)))
    return float(now)


def _cross_section(op: str, child: Node, ctx: Context, back: int) -> float:
    """The ticker's rank or percentile of the child, across the strategy's tickers.

    Ties share their mean rank. A ticker whose child has no value is left out of the ranks.

    Args:
        op: "rank" (1 is the lowest) or "percentile" (the rank over the count).
        child: The child node.
        ctx: The reading.
        back: The offset.

    Returns:
        The value.

    Raises:
        Short: The ticker's own child has no value.
    """
    mine = value(child, ctx, back)
    others = []
    for ticker in ctx.tickers:
        other = replace(ctx, ticker=ticker)
        try:
            others.append(value(child, other, back))
        except Short:
            continue
    rank = sum(o < mine for o in others) + (sum(o == mine for o in others) + 1) / 2
    return rank if op == "rank" else rank / len(others)


def _priced(ctx: Context) -> tuple[str, ...]:
    """Tickers that have at least one visible close at ``ctx.now`` (#3016).

    Args:
        ctx: The reading context with the strategy's full ticker list.

    Returns:
        The tickers whose price series has at least one bar with a close.
    """
    return tuple(t for t in ctx.tickers if replace(ctx, ticker=t).priced_stamps())


def _sprt_tracker(sizing: Mapping[str, Any], parameters: Parameters) -> SPRTTracker | None:
    """Build a causal SPRT tracker when ``rule.sizing`` enables SPRT sizing (#3039).

    Args:
        sizing: Checked ``rule.sizing`` mapping.
        parameters: The strategy's named parameters.
    """
    if "sprt_sharpe" not in sizing:
        return None
    sharpe = float(parameters[sizing["sprt_sharpe"]])
    mode = str(sizing.get("sprt_mode", "smooth"))
    min_obs = (
        int(float(parameters[sizing["sprt_min_obs"]])) if "sprt_min_obs" in sizing else MIN_OBS
    )
    start_raw = sizing.get("sprt_start")
    start = date.fromisoformat(str(start_raw)) if start_raw is not None else None
    return SPRTTracker(annual_sharpe=sharpe, mode=mode, min_obs=min_obs, start=start)


def _apply_sprt(
    tracker: SPRTTracker, out: dict[str, float], data: Feed, ctx: Context, now: datetime
) -> dict[str, float]:
    """Scale target weights causally through ``tracker`` using only prices visible at ``now``.

    Args:
        tracker: Stateful causal SPRT tracker.
        out: Unscaled target weights for the upcoming period.
        data: Feed of visible bars up to ``now``.
        ctx: Evaluation context for bar frequency lookup.
        now: Current rebalance timestamp.
    """
    prices: dict[str, float] = {}
    for ticker in set(out) | set(tracker._prev_weights):
        bars = data.ticker(ticker)
        if bars and (close := bars[-1].values.get(CLOSE)) is not None:
            prices[ticker] = float(close)
    sample_ticker = next(iter(out), next(iter(ctx.tickers), None))
    py = per_year_stamps(ctx.bar_stamps(sample_ticker)) if sample_ticker is not None else 252.0
    return tracker.step(out, prices, now, py)


def interpret(rule: Mapping[str, Any], tickers: Sequence[str],
              parameters: Parameters) -> Callable[[Feed, datetime], dict[str, float]]:  # fmt: skip
    """The ``targets(data, now)`` function of a checked rule.

    Args:
        rule: The rule (:func:`check`).
        tickers: The strategy's tickers.
        parameters: The strategy's parameters.

    Returns:
        The function. A ticker with no visible close yet, or whose score or condition has no
        value yet, isn't held (#3016).
    """
    history: dict[tuple[str, ...], _Track] = {}
    clocks: dict[int, tuple[Node, str]] = {}  # each node's clock, found once (#1074)
    tracker = _sprt_tracker(rule["sizing"], parameters)

    def targets(data: Feed, now: datetime) -> dict[str, float]:
        """The rule's shares, from the bars in ``data`` at ``now``.

        Args:
            data: The bars visible at ``now``.
            now: The evaluation moment, used by ``before`` and ``after`` (#644).

        Returns:
            Each ticker's share.
        """
        ctx = Context(
            data,
            tickers,
            parameters,
            now=now,
            history=history,  # pragma: no mutate, equivalent: cache across rebalances only
            clocks=clocks,  # pragma: no mutate, equivalent: cache across rebalances only
        )
        ctx = replace(ctx, tickers=_priced(ctx))
        scores = {}  # score each ticker whose condition holds at now; skip short or non-finite
        for ticker in ctx.tickers:
            mine = replace(ctx, ticker=ticker)
            try:
                if "when" in rule and value(rule["when"], mine) == 0:
                    continue
                score = value(rule["score"], mine)
            except Short:
                continue
            if math.isfinite(score):
                scores[ticker] = score
        out = size(scores, ctx, rule["sizing"], score_node=rule["score"], eval_node=value)
        out = scaled(rule.get("scale"), out, ctx, value)
        return out if tracker is None else _apply_sprt(tracker, out, data, ctx, now)

    return targets
