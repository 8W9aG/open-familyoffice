"""Continuous sizing: volatility scale-up, Carver forecasts, Kelly and buffers (#1429)."""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Iterable, Mapping
from dataclasses import replace
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice.rules.bartime import per_year_stamps
from open_familyoffice.rules.change_moments import moment
from open_familyoffice.rules.interpreter_context import Context, Node, Short

if TYPE_CHECKING:
    from open_familyoffice.units import Strategy

EvalNode = Callable[[Node, Context, int], float]
DEFAULT_FORECAST_CAP = 2.0  # Carver's ±20 cap divided by average absolute forecast 10


def _price_slice(ctx: Context, ticker: str, count: int) -> list[float]:
    """Read the newest ``count`` close prices for ``ticker``, oldest first.

    Args:
        ctx: The reading context.
        ticker: The ticker id.
        count: Number of consecutive prices needed.

    Returns:
        The newest ``count`` closes in chronological order.

    Raises:
        Short: Fewer than ``count`` closes are available.
    """
    xs, n = replace(ctx, ticker=ticker).input("price", {})
    if count > n:
        raise Short
    return xs[n - count : n]


def _book_returns(ctx: Context, shares: Mapping[str, float], window: int) -> np.ndarray:
    """Trailing ``window`` one-bar returns of a weighted book.

    Args:
        ctx: The reading context.
        shares: Each ticker's weight.
        window: Number of trailing one-bar returns, at least 2.

    Returns:
        1-D NumPy array of book returns over the last ``window`` bars.

    Raises:
        Short: Any held ticker lacks ``window + 1`` nonzero prices.
    """
    book = np.zeros(window, dtype=float)
    for ticker, w in shares.items():
        prices = np.asarray(_price_slice(ctx, ticker, window + 1), dtype=float)
        if bool(np.any(prices[:-1] == 0.0)):
            raise Short
        book += w * (prices[1:] / prices[:-1] - 1.0)
    return book


def _volatility(ctx: Context, shares: Mapping[str, float], window: int) -> float:
    """The annual volatility of a book of ``shares`` over the last ``window`` bars.

    Args:
        ctx: The reading context.
        shares: Each ticker's weight.
        window: The window, in bars, at least 2.

    Returns:
        The annualised volatility.

    Raises:
        Short: Any held ticker lacks ``window + 1`` nonzero prices.
    """
    book = _book_returns(ctx, shares, window)
    stamps = ctx.bar_stamps(next(iter(shares)))
    return float(np.std(book, ddof=1)) * math.sqrt(per_year_stamps(stamps))


def _sides(
    scores: Mapping[str, float], side: str, top: int | None, gross: float
) -> tuple[list[tuple[list[str], float]], float]:
    """The tickers on each side of the book, each side's signed budget, and the centre.

    Args:
        scores: Each held ticker's score.
        side: One of :data:`rules.SIDES`.
        top: How many to hold on each side, or None for all.
        gross: The gross exposure budget.

    Returns:
        Each side as its tickers and budget, and the neutral centre score.
    """
    order = sorted(scores, key=lambda t: (-scores[t], t))
    if side == "long":
        return [(order[:top], gross)], 0.0
    if side in ("sign", "balanced"):
        longs = [t for t in order if scores[t] > 0][:top]
        shorts = [t for t in order if scores[t] < 0][::-1][:top]
        if side == "balanced":  # each side has half, however many tickers it holds (#4585)
            return [(longs, gross / 2), (shorts, -gross / 2)], 0.0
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


def _basis(
    ticker: str, score: float, centre: float, ctx: Context, sizing: Mapping[str, Any]
) -> float:
    """A ticker's unnormalised weight before scaling to its side's budget.

    Args:
        ticker: The ticker id.
        score: Its score.
        centre: The neutral score for its side.
        ctx: The reading context.
        sizing: The rule's sizing mapping.

    Returns:
        The unnormalised weight; values at or below 0 exclude the ticker.
    """
    if sizing["weights"] == "equal":
        return 1.0
    if sizing["weights"] == "score":
        return score - centre if sizing["side"] == "long" else abs(score - centre)
    window = int(ctx.number(sizing["window"]))
    vol = moment("volatility", _price_slice(ctx, ticker, window + 1))
    return 1 / vol if vol > 0 else 0.0


def _avg_abs_score(
    ticker: str, score_node: Node, window: int, ctx: Context, eval_node: EvalNode
) -> float:
    """Trailing average absolute value of ``score_node`` for ``ticker``, past-only (#1429).

    Args:
        ticker: The ticker id.
        score_node: The rule's ``score`` expression node.
        window: Trailing bar count to average over.
        ctx: The reading context.
        eval_node: Callback evaluating a node at a bar offset.

    Returns:
        Mean absolute score over the available past bars, or ``0.0`` with under 2 values.
    """
    mine = replace(ctx, ticker=ticker)
    seen: list[float] = []
    for back in range(window):
        try:
            v = eval_node(score_node, mine, back)
        except Short:
            break
        if math.isfinite(v):
            seen.append(abs(v))
    return statistics.fmean(seen) if len(seen) >= 2 else 0.0


def _forecast_unit(ticker: str, ctx: Context, sizing: Mapping[str, Any], slots: int) -> float:
    """One ticker's volatility-scaled unit share for Carver forecast sizing (#1429).

    Args:
        ticker: The ticker id.
        ctx: The reading context.
        sizing: The rule's sizing mapping.
        slots: Number of instrument slots sharing the risk budget.

    Returns:
        Unit position size at a forecast ratio of 1.0, or ``0.0`` when volatility is 0.
    """
    window = int(ctx.number(sizing["window"]))
    for name, power in (("target_volatility", 1), ("target_variance", 2)):
        if name in sizing:
            vol = _volatility(ctx, {ticker: 1.0}, window)
            return (ctx.number(sizing[name]) / vol**power) / slots if vol > 0 else 0.0
    gross = ctx.number(sizing["gross"]) if "gross" in sizing else 1.0
    return gross / slots


def _forecast_shares(
    scores: Mapping[str, float],
    ctx: Context,
    sizing: Mapping[str, Any],
    score_node: Node,
    eval_node: EvalNode,
) -> dict[str, float]:
    """Carver-style forecast-scaled shares: clipped signal strength times risk unit (#1429).

    Args:
        scores: Each active ticker's score.
        ctx: The reading context.
        sizing: The rule's sizing mapping.
        score_node: The rule's ``score`` node for trailing normalisation.
        eval_node: Callback evaluating a node at a bar offset.

    Returns:
        Each ticker's share, with total gross held at the scale-up cap or ``gross``.
    """
    top = int(ctx.number(sizing["top"])) if "top" in sizing else None
    gross = ctx.number(sizing["gross"]) if "gross" in sizing else 1.0
    # Cap total gross at the scale-up cap when set, otherwise at gross.
    max_gross = ctx.number(sizing["leverage"]) if "leverage" in sizing else gross
    f_cap = ctx.number(sizing["forecast_cap"]) if "forecast_cap" in sizing else DEFAULT_FORECAST_CAP
    window = int(ctx.number(sizing["window"]))
    sides, centre = _sides(scores, sizing["side"], top, gross)
    slots = len(ctx.tickers)
    out: dict[str, float] = {}
    for chosen, _budget in sides:
        for t in chosen:
            avg_abs = _avg_abs_score(t, score_node, window, ctx, eval_node)
            if avg_abs <= 0:
                continue
            raw = scores[t] - centre
            if sizing["side"] == "long" and raw <= 0:
                continue
            scaled = max(-f_cap, min(f_cap, raw / avg_abs))
            try:
                unit = _forecast_unit(t, ctx, sizing, slots)
            except Short:
                continue
            if unit <= 0:
                continue
            w = scaled * unit
            if "cap" in sizing:
                w = math.copysign(min(abs(w), ctx.number(sizing["cap"])), w)
            out[t] = w
    total = sum(abs(w) for w in out.values())
    if total > max_gross:
        scale = max_gross / total
        out = {t: w * scale for t, w in out.items()}
    return out


def _scale_kelly(
    out: dict[str, float], ctx: Context, sizing: Mapping[str, Any]
) -> dict[str, float]:
    """Scale a book by Baker and McHale shrunk fractional Kelly (#1429).

    Args:
        out: Unscaled ticker shares.
        ctx: The reading context.
        sizing: The rule's sizing mapping containing ``kelly`` and ``window``.

    Returns:
        Shrunk Kelly shares, or empty when trailing mean edge is not positive.
    """
    window = int(ctx.number(sizing["window"]))
    try:
        book = _book_returns(ctx, out, window)
    except Short:
        return {}
    mu = float(np.mean(book))
    var = float(np.var(book, ddof=1))
    if mu <= 0.0 or var <= 0.0:
        return {}
    # The shrinkage of Baker and McHale (2013), Eq. 5: edge^2 / (edge^2 + SE^2).
    shrink = (mu * mu) / (mu * mu + var / len(book))
    current = sum(abs(w) for w in out.values())
    max_scale = (ctx.number(sizing["leverage"]) / current) if "leverage" in sizing else 1.0
    scale = min(max_scale, ctx.number(sizing["kelly"]) * shrink * (mu / var))
    return {t: w * scale for t, w in out.items()}


def _scale_risk_target(
    out: dict[str, float], ctx: Context, sizing: Mapping[str, Any]
) -> dict[str, float]:
    """Scale a book to ``target_volatility`` or ``target_variance``, up to its cap (#1429).

    Args:
        out: Unscaled ticker shares.
        ctx: The reading context.
        sizing: The rule's sizing mapping.

    Returns:
        Volatility- or variance-targeted shares, or empty if trailing prices are short.
    """
    for name, power in (("target_volatility", 1), ("target_variance", 2)):
        if name not in sizing or not out:
            continue
        try:
            vol = _volatility(ctx, out, int(ctx.number(sizing["window"])))
        except Short:
            return {}
        if vol > 0:
            current = sum(abs(w) for w in out.values())
            max_scale = (ctx.number(sizing["leverage"]) / current) if "leverage" in sizing else 1.0
            scale = min(max_scale, ctx.number(sizing[name]) / vol**power)
            out = {t: w * scale for t, w in out.items()}
    return out


def size(
    scores: Mapping[str, float],
    ctx: Context,
    sizing: Mapping[str, Any],
    score_node: Node | None = None,
    eval_node: EvalNode | None = None,
) -> dict[str, float]:
    """Turn the held tickers' scores into shares, by the rule's sizing (#612, #1429).

    Args:
        scores: Each held ticker's score.
        ctx: The reading context.
        sizing: The rule's sizing mapping.
        score_node: Optional ``score`` node, required when ``weights`` is ``forecast``.
        eval_node: Optional node evaluator, required when ``weights`` is ``forecast``.

    Returns:
        Each ticker's share, with gross exposure held at ``gross`` or the scale-up cap.

    Raises:
        ValueError: ``weights`` is ``forecast`` without ``score_node`` and ``eval_node``.
    """
    if sizing["weights"] == "forecast":
        if score_node is None or eval_node is None:
            raise ValueError("weights: forecast requires score_node and eval_node")
        out = _forecast_shares(scores, ctx, sizing, score_node, eval_node)
        return _scale_kelly(out, ctx, sizing) if "kelly" in sizing and out else out
    top = int(ctx.number(sizing["top"])) if "top" in sizing else None
    gross = ctx.number(sizing["gross"]) if "gross" in sizing else 1.0
    sides, centre = _sides(scores, sizing["side"], top, gross)
    out = {}
    if sizing["weights"] == "share":  # the score is the share, scaled down to gross (#4813)
        shrink = max(1.0, sum(map(abs, scores.values())) / gross)
        out, sides = {t: s / shrink for t, s in scores.items() if s}, []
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
    if "cap" in sizing:
        cap = ctx.number(sizing["cap"])
        out = {t: math.copysign(min(abs(w), cap), w) for t, w in out.items()}
    if "kelly" in sizing and out:
        return _scale_kelly(out, ctx, sizing)
    return _scale_risk_target(out, ctx, sizing)


def buffer_of(strategy: Strategy) -> float | None:
    """Return a strategy's trading buffer fraction, or None when unset (#1429).

    Args:
        strategy: The strategy unit.

    Returns:
        The buffer parameter value in ``(0, 1]``, or None.
    """
    if strategy.rule is None or "buffer" not in strategy.rule["sizing"]:
        return None
    return float(strategy.parameters[strategy.rule["sizing"]["buffer"]])


def apply_buffer(
    target: Mapping[str, float],
    drifted: Mapping[str, float],
    buffer: float,
    max_gross: float,
) -> dict[str, float]:
    """Keep a held position when its target moves by at most ``buffer`` of its size (#1429).

    Args:
        target: Desired target weights at the current bar.
        drifted: Currently held weights drifted to the current bar.
        buffer: Fractional tolerance in ``(0, 1]`` relative to ``abs(held)``.
        max_gross: Maximum permitted gross exposure for the strategy.

    Returns:
        Buffered target weights, falling back to ``target`` if holding would exceed
        ``max_gross``.
    """
    out: dict[str, float] = {}
    for ticker in sorted(set(target) | set(drifted)):
        want = target.get(ticker, 0.0)
        held = drifted.get(ticker, 0.0)
        if held != 0.0 and want != 0.0 and abs(want - held) <= buffer * abs(held):
            out[ticker] = held
        elif want != 0.0:
            out[ticker] = want
    if sum(abs(w) for w in out.values()) > max_gross + 1e-9:
        return dict(target)
    return out


def drift(targets: Mapping[str, float], then: Mapping[str, float],
          prices: Mapping[str, float]) -> dict[str, float]:  # fmt: skip
    """The weights ``targets``, set at the prices ``then``, drifted to the prices ``prices``.

    The tick reads a unit's ledger with this rule (``tick_reads.drifted_at``, #1640). A
    portfolio's backtest reads each buffered member's own book with it (#3473). A ticker with
    no price at either end keeps its weight. Every ticker keeps its weight when the book's
    value is 0 or less.

    Args:
        targets: The weights set.
        then: Each ticker's price when the weights were set.
        prices: Each ticker's price now.

    Returns:
        The drifted weights.

    Examples:
        >>> drift({"A": 0.5, "B": 0.5}, {"A": 10.0, "B": 10.0}, {"A": 12.0, "B": 10.0})
        {'A': 0.5454545454545454, 'B': 0.45454545454545453}
    """
    moves = {t: prices[t] / then[t] - 1 if then.get(t) and t in prices else 0.0
             for t in targets}  # fmt: skip
    value = 1 + sum(w * moves[t] for t, w in targets.items())
    if value <= 0:
        return dict(targets)
    return {t: w * (1 + moves[t]) / value for t, w in targets.items()}


def prices_at(closes: Mapping[str, Mapping[Any, float]], now: Any,
              tickers: Iterable[str]) -> dict[str, float]:  # fmt: skip
    """Each ticker's close at ``now``, for the tickers that have one (#3473).

    A market's closes are its fill prices, which ``harness.simulate`` drifts the weights by.

    Args:
        closes: Each ticker's closes, by time (``Market.closes``).
        now: The time.
        tickers: The tickers.

    Returns:
        Each ticker's price.

    Examples:
        >>> prices_at({"A": {1: 10.0}, "B": {2: 5.0}}, 1, ["A", "B", "C"])
        {'A': 10.0}
    """
    return {t: closes[t][now] for t in tickers if now in closes.get(t, {})}


def net_buffer(target: Mapping[str, float], held: Mapping[str, float],
               buffer: float) -> dict[str, float]:  # fmt: skip
    """A portfolio's net weights, with each held weight kept inside its buffer (#1640).

    The rule is :func:`apply_buffer`'s. The most gross exposure is the larger of 1 and the
    target's own. So a kept weight never takes the book past both.

    Args:
        target: The portfolio's net target weights now.
        held: The portfolio's weights now: drifted in a backtest, last set in the tick.
        buffer: The portfolio's ``buffer``, in ``(0, 1]``.

    Returns:
        The buffered net weights.

    Examples:
        >>> net_buffer({"A": 0.5, "B": 0.5}, {"A": 0.52, "B": 0.48}, 0.1)
        {'A': 0.52, 'B': 0.48}
        >>> net_buffer({"A": 0.5}, {"A": 0.6}, 0.1)
        {'A': 0.5}
    """
    return apply_buffer(target, held, buffer, max(1.0, sum(abs(w) for w in target.values())))
