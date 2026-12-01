"""The interpreter of a strategy's rule (#612): it reads the nodes and sizes the book.

:mod:`open_familyoffice.spec` checks a rule against the grammar. This module runs a checked
rule on the bars that a strategy may see. :func:`interpret` gives the ``targets(data, now)``
function that the harness and the tick call.

Each node reads its children at an offset of ``back`` bars of each input. So ``lag`` and the
crossings need no state, and a node never reads a bar after the last one in ``data``. A
ticker whose score or condition has no value yet, from too few bars or a division by 0, is
not held (:class:`Short`).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.bartime import event_stamps, hours, in_window, per_year, weekend
from open_familyoffice.feed import Readings as Feed
from open_familyoffice.spec import EVENT_WINDOWS, PAIRS, WINDOWED, Parameters

Node = Mapping[str, Any]
CLOSE, VALUE = "Close", "value"  # the fields that price and series read by default
INPUTS = ("price", "series", "clock", "filed", "insider", "earnings", "member", "since")


class Short(Exception):  # noqa: N818 (not an error: a value can't be read yet)
    """A node has no value at this time: too few bars, or a division by zero."""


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

    def number(self, name: str) -> float:
        """A parameter's value.

        Args:
            name: Its name.

        Returns:
            Its value, as a float.
        """
        return float(self.parameters[name])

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
        if op in ("filed", "insider", "earnings", "member", "since"):  # ticker's own extra series
            fields = {"filed": ("field", VALUE), "insider": ("field", VALUE),
                      "earnings": ("field", VALUE), "member": ("index", "member"),
                      "since": ("event", "days")}  # fmt: skip
            name, field = fields[op]
            key: tuple[str, ...] = (self.ticker, op, args[name])
            if key not in self.cache:
                read = getattr(self.data, op)
                bars = read(self.ticker, args[name])
                self.cache[key] = [float(b.values[field]) for b in bars if field in b.values]
            return self.cache[key]
        if op == "clock":
            key = (self.ticker, CLOSE, args["zone"])
        elif op == "price":
            key = (self.ticker, CLOSE, str((args or {}).get("days") == "weekdays"))
        else:
            key = (args["dataset"], args["symbol"], args.get("field", VALUE))
        if key not in self.cache:
            bars = self.data.ticker(self.ticker) if op != "series" else next(
                (self.data.series[s] for s in self.data.series
                 if (s.dataset, s.symbol) == key[:2]), [])  # fmt: skip
            if op == "clock":
                self.cache[key] = [hours(b.time, args["zone"]) for b in bars if CLOSE in b.values]
            elif op == "price":
                weekdays = key[-1] == "True"
                self.cache[key] = [float(b.values[CLOSE]) for b in bars if CLOSE in b.values
                                   and not (weekdays and weekend(b.time))]  # fmt: skip
            else:
                self.cache[key] = [float(b.values[key[-1]]) for b in bars if key[-1] in b.values]
        return self.cache[key]


def value(n: Node, ctx: Context, back: int = 0) -> float:
    """A node's value, ``back`` bars before the last.

    Args:
        n: The node.
        ctx: The reading.
        back: The offset, in bars of each input.

    Returns:
        The value. A condition is 1.0 when true and 0.0 when false.

    Raises:
        Short: The node has no value then.
    """
    [(op, args)] = n.items()
    args = args or {}  # "price:" with no fields parses as None
    # An input reads its own bars. Every other node reads its children at an offset.
    if op in INPUTS:
        xs = ctx.values(op, args)
        if back >= len(xs):
            raise Short
        return xs[-1 - back]
    if op == "value":
        return ctx.number(args["name"])
    if op == "lag":
        return value(args["of"], ctx, back + int(ctx.number(args["bars"])))
    if op in WINDOWED:
        return _windowed(op, args["of"], int(ctx.number(args["window"])), ctx, back)
    if op in PAIRS:
        return _pair(op, args["a"], args["b"], ctx, back)
    if op in EVENT_WINDOWS:
        return _event_window(op, args, ctx, back)
    if op == "forecast":
        return _forecast(args, ctx, back)
    # A condition is 1.0 or 0.0, so and, or and not read any nonzero value as true.
    if op in ("and", "or"):
        found = [value(child, ctx, back) != 0 for child in args["of"]]
        return float(all(found) if op == "and" else any(found))
    if op == "not":
        return float(value(args["of"], ctx, back) == 0)
    return _cross_section(op, args["of"], ctx, back)


def _event_window(op: str, args: Mapping[str, Any], ctx: Context, back: int) -> float:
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
    key = (args["dataset"], args["symbol"], args.get("field") or "")
    if key not in ctx.stamps:
        bars = next(
            (ctx.data.series[s] for s in ctx.data.series if (s.dataset, s.symbol) == key[:2]), []
        )
        ctx.stamps[key] = event_stamps(bars, args.get("field"))
    return float(in_window(ctx.stamps[key], ref, ctx.number(args["hours"]), after=op == "after"))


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
    rows, ys = [], []
    for k in range(window):
        ys.append(value(args["y"], ctx, back + k * step))
        rows.append([1.0, *(value(x, ctx, back + k * step + ahead) for x in args["x"])])
    beta = np.linalg.lstsq(np.array(rows), np.array(ys), rcond=None)[0]
    return float(beta @ np.array([1.0, *(value(x, ctx, back) for x in args["x"])]))


def _windowed(op: str, child: Node, window: int, ctx: Context, back: int) -> float:
    """A windowed operator over the child's last ``window`` bars.

    ``return`` is the change over the window. ``volatility`` is the standard deviation of the
    child's one-bar changes over the window.

    Args:
        op: One of :data:`WINDOWED`.
        child: The child node.
        window: The window, in bars, at least 1.
        ctx: The reading.
        back: The offset.

    Returns:
        The value.

    Raises:
        Short: The window is under 2 where it needs 2, or a level is 0.
    """
    if op == "return":
        start = value(child, ctx, back + window)
        if start == 0:
            raise Short
        return value(child, ctx, back) / start - 1
    # A volatility reads one bar more than the window, for the first one-bar change.
    if op == "volatility":
        xs = [value(child, ctx, back + k) for k in range(window + 1)]
        if 0 in xs[1:] or window < 2:
            raise Short
        return statistics.stdev(xs[k] / xs[k + 1] - 1 for k in range(window))
    xs = [value(child, ctx, back + k) for k in range(window)]
    if op == "mean":
        return statistics.fmean(xs)
    if op == "min":
        return min(xs)
    if op == "sum":
        return sum(xs)
    if op == "median":
        return statistics.median(xs)
    spread = statistics.stdev(xs) if window > 1 else 0.0
    if spread == 0:
        raise Short
    return (xs[0] - statistics.fmean(xs)) / spread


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


def _change(ctx: Context, ticker: str, back: int) -> float:
    """A ticker's one-bar change in price, ``back`` bars before the last.

    Args:
        ctx: The reading.
        ticker: The ticker.
        back: The offset.

    Returns:
        The change.
    """
    return _windowed("return", {"price": {}}, 1, replace(ctx, ticker=ticker), back)


def _volatility(ctx: Context, shares: Mapping[str, float], window: int) -> float:
    """The annual volatility of a book of ``shares`` over the last ``window`` bars.

    Args:
        ctx: The reading.
        shares: Each ticker's share.
        window: The window, in bars, at least 2.

    Returns:
        The volatility.
    """
    returns = [sum(w * _change(ctx, t, k) for t, w in shares.items()) for k in range(window)]
    times = [b.time for b in ctx.data.ticker(next(iter(shares)))]
    return statistics.stdev(returns) * math.sqrt(per_year(times))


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

    def targets(data: Feed, now: datetime) -> dict[str, float]:
        """The rule's shares, from the bars in ``data`` at ``now``.

        Args:
            data: The bars visible at ``now``.
            now: The evaluation moment, used by ``before`` and ``after`` (#644).

        Returns:
            Each ticker's share.
        """
        ctx = Context(data, tickers, parameters, now=now)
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
        return size(scores, ctx, rule["sizing"])

    return targets
