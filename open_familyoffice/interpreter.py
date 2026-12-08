"""The interpreter of a strategy's rule (#612): it reads the nodes and sizes the book.

:mod:`open_familyoffice.spec` checks a rule against the grammar. This module runs a checked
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
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.bartime import per_year, per_year_stamps
from open_familyoffice.change_moments import OPS, moment
from open_familyoffice.feed import Readings as Feed
from open_familyoffice.interpreter_context import (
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
    event_window,
)
from open_familyoffice.regimes.scale import scaled
from open_familyoffice.spec import EVENT_WINDOWS, PAIRS, WINDOWED, Parameters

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
    return [value(child, ctx, back + k) for k in range(count - 1, -1, -1)]


def _windowed(op: str, child: Node, window: int, ctx: Context, back: int) -> float:
    """A windowed operator over the child's last ``window`` bars.

    ``return`` is the change over the window. ``volatility`` is the standard deviation of the
    child's one-bar changes over the window. ``skewness`` is their moment coefficient of
    skewness (#2029). ``efficiency`` is Kaufman's efficiency ratio (#1302).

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


# Sizing


def _volatility(ctx: Context, shares: Mapping[str, float], window: int) -> float:
    """The annual volatility of a book of ``shares`` over the last ``window`` bars.

    Args:
        ctx: The reading.
        shares: Each ticker's share.
        window: The window, in bars, at least 2.

    Returns:
        The volatility.

    Raises:
        Short: Any held ticker lacks ``window + 1`` nonzero prices.
    """
    book = np.zeros(window, dtype=float)
    # Accumulate each ticker's trailing one-bar returns in NumPy using cached prices.
    for ticker, w in shares.items():
        prices = np.asarray(
            _window_slice({"price": {}}, window + 1, replace(ctx, ticker=ticker), 0), dtype=float
        )
        if bool(np.any(prices[:-1] == 0.0)):
            raise Short
        book += w * (prices[1:] / prices[:-1] - 1.0)
    stamps = ctx.bar_stamps(next(iter(shares)))
    return float(np.std(book, ddof=1)) * math.sqrt(per_year_stamps(stamps))


def size(scores: Mapping[str, float], ctx: Context, sizing: Mapping[str, Any]) -> dict[str, float]:
    """Turn the held tickers' scores into shares, by the rule's sizing.

    - ``long``: the top ``top`` scores, or every ticker, long.
    - ``long_short``: the top ``top`` long and the bottom ``top`` short, or every ticker
      above the scores' mean long and every one below it short. Each side gets half the
      gross.
    - ``sign``: every ticker with a score above 0 long and every one below 0 short, or the
      ``top`` highest and the ``top`` lowest of them. Each side's share of the gross is its
      share of the tickers held, so equal weights give each ticker the same share. Unlike
      ``long_short``, it can hold one ticker, whose score is its own mean (#821).
    - ``weights``: ``equal``, ``score`` or ``inverse_volatility``. ``score`` is the distance
      of the score from 0 (long and sign) or from the mean (long-short). A long ticker's score must
      be above 0. ``inverse_volatility`` is 1/σ of the ticker's one-bar changes over
      ``window``.
    - ``cap`` caps each share, and the rest stays in cash. ``target_volatility`` scales the
      book down to that annual volatility on its last ``window`` bars, never up.
      ``target_variance`` scales it by c/σ² instead, with σ² the annual variance on the same
      bars, as Moreira and Muir do (#822), never up.

    Args:
        scores: Each held ticker's score.
        ctx: The reading.
        sizing: The rule's sizing.

    Returns:
        Each ticker's share. The shares' absolute values sum to at most ``gross``.
    """
    top = int(ctx.number(sizing["top"])) if "top" in sizing else None
    gross = ctx.number(sizing["gross"]) if "gross" in sizing else 1.0
    sides, centre = _sides(scores, sizing["side"], top, gross)
    out: dict[str, float] = {}
    # Within a side, each ticker's share is its weight over the side's total weight.
    for chosen, budget in sides:
        basis = {}
        for t in chosen:
            try:
                basis[t] = _basis(t, scores[t], centre, ctx, sizing)
            except Short:
                continue
        basis = {t: b for t, b in basis.items() if b > 0}
        total = sum(basis.values())
        for t, b in basis.items():
            out[t] = budget * b / total
    # The cap and the volatility target only shrink shares, so the gross can't grow.
    if "cap" in sizing:
        cap = ctx.number(sizing["cap"])
        out = {t: math.copysign(min(abs(w), cap), w) for t, w in out.items()}
    for name, power in (("target_volatility", 1), ("target_variance", 2)):
        if name not in sizing or not out:
            continue
        try:
            vol = _volatility(ctx, out, int(ctx.number(sizing["window"])))
        except Short:
            return {}
        if vol > 0:
            scale = min(1.0, ctx.number(sizing[name]) / vol**power)
            out = {t: w * scale for t, w in out.items()}
    return out


def _sides(scores: Mapping[str, float], side: str, top: int | None,
           gross: float) -> tuple[list[tuple[list[str], float]], float]:  # fmt: skip
    """The tickers on each side of the book, each side's signed budget, and the centre.

    Args:
        scores: Each held ticker's score.
        side: "long", "long_short" or "sign".
        top: How many to hold on each side, or None for all.
        gross: The gross exposure.

    Returns:
        Each side as its tickers and its budget, and the score that weighs 0: 0 for long and
        sign, the scores' mean for long-short.
    """
    order = sorted(scores, key=lambda t: (-scores[t], t))
    if side == "long":
        return [(order[:top], gross)], 0.0
    if side == "sign":
        longs = [t for t in order if scores[t] > 0][:top]
        shorts = [t for t in order if scores[t] < 0][::-1][:top]
        held = len(longs) + len(shorts)
        if not held:
            return [], 0.0
        return [(longs, gross * len(longs) / held), (shorts, -gross * len(shorts) / held)], 0.0
    centre = statistics.fmean(scores.values()) if scores else 0.0
    if top is None:
        longs = [t for t in order if scores[t] > centre]
        shorts = [t for t in order if scores[t] < centre]
    else:
        n = min(top, len(order) // 2)
        longs, shorts = order[:n], order[len(order) - n :]
    return [(longs, gross / 2), (shorts, -gross / 2)], centre


def _basis(ticker: str, score: float, centre: float, ctx: Context,
           sizing: Mapping[str, Any]) -> float:  # fmt: skip
    """A ticker's weight before its side's shares are scaled to the side's budget.

    Args:
        ticker: The ticker.
        score: Its score.
        centre: The score that weighs 0: 0 for long and sign, the mean for long-short.
        ctx: The reading.
        sizing: The rule's sizing.

    Returns:
        The weight. A weight of 0 or below leaves the ticker out.
    """
    if sizing["weights"] == "equal":
        return 1.0
    if sizing["weights"] == "score":
        return score - centre if sizing["side"] == "long" else abs(score - centre)
    vol = _windowed("volatility", {"price": {}}, int(ctx.number(sizing["window"])),
                    replace(ctx, ticker=ticker), 0)  # fmt: skip
    return 1 / vol if vol > 0 else 0.0


def interpret(rule: Mapping[str, Any], tickers: Sequence[str],
              parameters: Parameters) -> Callable[[Feed, datetime], dict[str, float]]:  # fmt: skip
    """The ``targets(data, now)`` function of a checked rule.

    Args:
        rule: The rule (:func:`check`).
        tickers: The strategy's tickers.
        parameters: The strategy's parameters.

    Returns:
        The function. A ticker whose score or condition has no value yet isn't held.
    """
    history: dict[tuple[str, ...], _Track] = {}
    clocks: dict[int, tuple[Node, str]] = {}  # each node's clock, found once (#1074)

    def targets(data: Feed, now: datetime) -> dict[str, float]:
        """The rule's shares, from the bars in ``data`` at ``now``.

        Args:
            data: The bars visible at ``now``.
            now: The evaluation moment, used by ``before`` and ``after`` (#644).

        Returns:
            Each ticker's share.
        """
        ctx = Context(data, tickers, parameters, now=now, history=history, clocks=clocks)
        scores = {}  # score each ticker whose condition holds at now; skip short or non-finite
        for ticker in tickers:
            mine = replace(ctx, ticker=ticker)
            try:
                if "when" in rule and value(rule["when"], mine) == 0:
                    continue
                score = value(rule["score"], mine)
            except Short:
                continue
            if math.isfinite(score):
                scores[ticker] = score
        return scaled(rule.get("scale"), size(scores, ctx, rule["sizing"]), ctx, value)

    return targets
