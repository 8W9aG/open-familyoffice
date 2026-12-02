"""The passive benchmarks a strategy is judged against, and one period's return (#261).

Buy and hold and 1/N run on the strategy's own times and costs (``harness.benchmark_runs``).
From decision rule version 5 (#961), a strategy may name ``cash`` or a tradable ticker id as
its benchmark. The harness also reports excess over its market's main competitor
(:data:`COMPETITORS`) as a non-gating warning. The stress report's inverse-volatility benchmark
is also one (``stress.py``). Each is a policy: target weights at a time, given drifted weights.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from itertools import pairwise
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice import fee_venues, futures, fxcarry, paydates
from open_familyoffice.actions import CLOSE, DIVIDEND, basis
from open_familyoffice.align import daily, trading_date
from open_familyoffice.dividend_tax import net_dividends
from open_familyoffice.evaluation import WARNING, Check, Estimate
from open_familyoffice.fetchers import backfill
from open_familyoffice.quotes import quoted
from open_familyoffice.schedule import DAILY, bar_horizon
from open_familyoffice.spreads import lagged, monthly

if TYPE_CHECKING:
    from open_familyoffice.harness import Market, Records, Run, Settings
    from open_familyoffice.units import Registry, Strategy

Policy = Callable[[datetime, dict[str, float]], dict[str, float]]  # (now, drifted) to targets
CASH = "cash"  # the bill-rate benchmark and main competitor for cash-based markets (#961)
# Automatic main competitor by market, reported beside the named benchmark (#961).
COMPETITORS: dict[str, str] = {
    "equities": "SPY",
    "crypto": "BTC-USD",
    "commodities": "GLD",
    "bonds": "AGG",
    "prediction markets": CASH,
    "sports betting": CASH,
    "fx": CASH,
}


def _period(m: Market, ticker: str, start: datetime, end: datetime) -> float:
    """A ticker's total return from one shared time to the next.

    Args:
        m: The market.
        ticker: The ticker.
        start: The period's start.
        end: The period's end.

    Returns:
        (P_end + the dividends that went ex after start and by end) / P_start − 1.
    """
    paid = sum(d for t, d in m.dividends[ticker].items() if start < t <= end)
    return (m.closes[ticker][end] + paid) / m.closes[ticker][start] - 1


def listed(tickers: Sequence[str], m: Market | None, now: datetime) -> list[str]:
    """The tickers that have a close at ``now``: those that are listed then (#862).

    Args:
        tickers: The universe.
        m: The market, or None to take every ticker.
        now: The time.

    Returns:
        The tickers, or all of them when none has a close.
    """
    found = [t for t in tickers if m is None or now in m.closes[t]]
    return found or list(tickers)


def buy_and_hold(tickers: Sequence[str], m: Market | None = None) -> Policy:
    """Equal shares of every listed ticker at the start, then no trade: the weights drift.

    Args:
        tickers: The universe.
        m: The market, to share the start among the tickers listed then, or None.

    Returns:
        The policy.
    """

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The equal shares at the start, then the drifted weights.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        held = listed(tickers, m, now)
        return drifted or dict.fromkeys(held, 1 / len(held))

    return policy


def one_over_n(tickers: Sequence[str], m: Market | None = None) -> Policy:
    """Equal shares of every listed ticker, rebalanced at each time.

    Args:
        tickers: The universe.
        m: The market, to share each time among the tickers listed then, or None.

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Equal shares of the tickers listed at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        held = listed(tickers, m, now)
        return dict.fromkeys(held, 1 / len(held))

    return policy


def _rolling_volatility(
    tickers: Sequence[str], m: Market, window: int
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Precompute each ticker's period returns and full-window standard deviations (#998).

    Args:
        tickers: The universe.
        m: The market.
        window: The rolling window length.

    Returns:
        Per-ticker return arrays and full-window standard deviation arrays.
    """
    divs = paydates.by_bar(m.dividends, m.times)
    steps: dict[str, np.ndarray] = {}
    full_stds: dict[str, np.ndarray] = {}
    for k in tickers:
        closes = m.closes[k]
        arr = np.array(
            [
                (
                    closes[end]
                    + (sum(divs[end][k].values()) if end in divs and k in divs[end] else 0.0)
                )
                / closes[start]
                - 1
                if start in closes and end in closes
                else math.nan
                for start, end in pairwise(m.times)
            ]
        )
        steps[k] = arr
        # Vectorize full-window stds once so policy reads them in O(1); force exact 0 on flat runs.
        if 2 <= window <= len(arr):
            wins = np.lib.stride_tricks.sliding_window_view(arr, window)
            full_stds[k] = np.where(np.ptp(wins, axis=1) == 0.0, 0.0, np.std(wins, axis=1, ddof=1))
    return steps, full_stds


def inverse_volatility(tickers: Sequence[str], m: Market, window: int) -> Policy:
    """Weights in proportion to 1/σ, rebalanced at each time (#332).

    σ is the standard deviation of a ticker's last ``window`` period returns before ``now``,
    so the weights never read the period they hold. With fewer than 2 past returns, or with
    tickers whose σ is 0, the weights are equal among those tickers.

    Args:
        tickers: The universe.
        m: The market, whose closes give the past returns.
        window: The past periods that σ spans, at least 2.

    Returns:
        The policy.
    """
    steps, full_stds = _rolling_volatility(tickers, m, window)

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The inverse-volatility weights at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        hi = bisect.bisect_right(m.times, now) - 1
        lo = max(0, hi - window)
        if hi - lo < 2:  # fewer than 2 past returns: no volatility yet
            return dict.fromkeys(tickers, 1 / len(tickers))
        # Read precomputed stds for full windows, and compute directly during warm-up.
        sigma: dict[str, float] = {}
        full = hi - lo == window and bool(full_stds)
        for k in tickers:
            if full:
                s = float(full_stds[k][lo])
                if not math.isnan(s):
                    sigma[k] = s
            else:
                win = steps[k][lo:hi]
                if not np.isnan(win).any():
                    sigma[k] = 0.0 if float(np.ptp(win)) == 0.0 else float(np.std(win, ddof=1))
        if not sigma:  # no ticker has a close at every time of the window (#854)
            return dict.fromkeys(tickers, 1 / len(tickers))
        if flat := [k for k, v in sigma.items() if v == 0.0]:
            return dict.fromkeys(flat, 1 / len(flat))
        inv = sum(1 / v for v in sigma.values())
        return {k: 1 / v / inv for k, v in sigma.items()}

    return policy


def hold_cash() -> Policy:
    """Hold only cash, earning the period's bill rate with no trades (#961).

    Returns:
        The policy.
    """

    def policy(_now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Return empty targets so all capital stays in cash.

        Args:
            _now: Unused.
            _drifted: Unused.

        Returns:
            An empty weight mapping.
        """
        return {}

    return policy


def competitor(registry: Registry, strategy: Strategy) -> str | None:
    """A strategy's automatic main market competitor, or None for mixed/unmapped markets.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The competitor's ticker id or :data:`CASH`, or None when tickers span different
        competitors or an unmapped market.
    """
    mapped = {COMPETITORS.get(registry.tickers[t].market) for t in strategy.tickers}
    return next(iter(mapped)) if len(mapped) == 1 else None


def benchmark_tickers(registry: Registry, strategy: Strategy) -> list[str]:
    """Extra registered ticker ids needed for a strategy's benchmark and main competitor.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        Unique registered ticker ids not already in ``strategy.tickers``.
    """
    own = set(strategy.tickers)
    names = (strategy.benchmark, competitor(registry, strategy))
    return list(
        dict.fromkeys(
            n
            for n in names
            if n is not None and n != CASH and n not in own and n in registry.tickers
        )
    )


def _carry_onto(
    raw: Mapping[datetime, float], times: Sequence[datetime], use_day: bool
) -> dict[datetime, float]:
    """Carry a ticker's closes point-in-time onto ``times`` within its span (#961).

    Args:
        raw: The ticker's closes by timestamp.
        times: The target times, in ascending order.
        use_day: Whether to match timestamps by trading date (``align.trading_date``).

    Returns:
        Closes keyed by target times inside the ticker's span.
    """
    by_key: dict[Any, float] = {}
    for t, val in sorted(raw.items()):
        by_key[trading_date(t) if use_day else t] = val
    pts = sorted(by_key.items())
    last_key = pts[-1][0]
    out: dict[datetime, float] = {}
    pos = 0
    price: float | None = None
    # Scan once in ascending order so each target time sees only prices on or before it.
    for t in times:
        k = trading_date(t) if use_day else t
        while pos < len(pts) and pts[pos][0] <= k:
            price = pts[pos][1]
            pos += 1
        if price is not None and k <= last_key:
            out[t] = price
    return out


def aligned_market(registry: Registry, records: Records, ticker: str, m: Market, at: datetime,
                   settings: Settings, bars: str = DAILY) -> Market | None:  # fmt: skip
    """Single-ticker market aligned onto ``m.times``, or None if data are missing (#961).

    Args:
        registry: The registry.
        records: Each series' stored lines.
        ticker: The registered ticker id to align.
        m: The strategy's market, supplying ``times`` and ``cash``.
        at: When the evaluation is made.
        settings: The tax regime and evaluation settings.
        bars: The bars of the ticker's series, for its back-fill delay (#1229).

    Returns:
        A single-ticker ``Market`` on ``m.times``, or None when fewer than 2 closes overlap.
    """
    if (unit := registry.tickers.get(ticker)) is None or (src := unit.sources[0]) not in records:
        return None
    shown = basis(records[src], at, backfill(bars).get(src.dataset))
    parsed = [(datetime.fromisoformat(b.time), b.values) for b in shown]
    raw_closes = {t: c for t, v in parsed if (c := v.get(CLOSE)) is not None and c > 0}
    if not raw_closes:
        return None
    use_day = daily(m.times) and daily(sorted(raw_closes))
    closes = _carry_onto(raw_closes, m.times, use_day)
    if len(closes) < 2:
        return None
    # Map daily dividends and volumes onto the matching trading-date timestamp of m.times.
    day_map = {trading_date(t): t for t in m.times} if use_day else {}
    stamp: Callable[[datetime], datetime] = (
        (lambda t: day_map.get(trading_date(t), t)) if use_day else (lambda t: t)
    )
    divs = {stamp(t): d for t, v in parsed if (d := v.get(DIVIDEND))}
    vols = {stamp(t): v["Volume"] for t, v in parsed if "Volume" in v}
    spreads = {ticker: quoted(lagged(monthly(shown)), unit.spread, {b.time[:7] for b in shown})}
    money = {ticker: unit.currency}
    pay_src = next((s for s in unit.sources if s.dataset == paydates.DATASET), None)
    pay_lags = {ticker: paydates.lags(records.get(pay_src, ()), at)} if pay_src else {}
    aligned = replace(
        m, closes={ticker: closes}, dividends=net_dividends({ticker: divs}, money, settings.regime),
        spreads=spreads, volumes={ticker: vols}, pay_lags=pay_lags, currencies=money,
        highs={}, lows={},
    )  # fmt: skip
    priced = futures.priced(aligned, {ticker: unit.contract})
    return fee_venues.venued(fxcarry.carried(priced, registry, records), registry)  # (#1347)


def _single_run(registry: Registry, records: Records, name: str, m: Market, at: datetime,
                settings: Settings, horizon: str = DAILY) -> Run | None:  # fmt: skip
    """Simulate cash or buy-and-hold of one ticker on ``m.times``, or None if unavailable.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        name: :data:`CASH` or a registered ticker id.
        m: The strategy's market.
        at: When the evaluation is made.
        settings: The venue, capital and tax regime.
        horizon: The strategy's horizon: when a pair is resized, and the bars to read.

    Returns:
        The benchmark run, or None when the ticker has fewer than 2 overlapping closes.
    """
    from open_familyoffice.harness import simulate  # a cycle

    if name == CASH:
        return simulate(m, hold_cash(), settings.venue, settings.capital)
    bars = bar_horizon(horizon)  # the bars of the ticker's series (#1229)
    bm = m if name in m.closes else aligned_market(registry, records, name, m, at, settings, bars)
    if bm is None:
        return None
    held = fxcarry.resized(buy_and_hold([name]), bm.carry, horizon)  # a pair keeps its share
    return simulate(bm, held, settings.venue, settings.capital)


def named_runs(
    registry: Registry,
    records: Records,
    strategy: Strategy,
    m: Market,
    at: datetime,
    settings: Settings,
) -> list[Run]:
    """The gating benchmark runs for ``strategy`` on ``m.times`` (#961).

    Defaults to buy-and-hold (plus 1/N for 2+ tickers) when ``strategy.benchmark`` is None.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategy: The strategy.
        m: Its market.
        at: When the evaluation is made.
        settings: The venue, capital and tax regime.

    Returns:
        The benchmark run(s); the first is passed to StepM.

    Raises:
        ValueError: A named ticker benchmark has fewer than 2 overlapping closes.
    """
    from open_familyoffice.harness import benchmark_runs  # a cycle

    if strategy.benchmark is None:
        return benchmark_runs(m, list(strategy.tickers), settings.venue, settings.capital,
                              strategy.horizon)  # fmt: skip
    run = _single_run(registry, records, strategy.benchmark, m, at, settings, strategy.horizon)
    if run is None:
        raise ValueError(
            f"benchmark {strategy.benchmark!r} has fewer than 2 closes on the run's times"
        )
    return [run]


def competitor_report(
    registry: Registry,
    records: Records,
    strategy: Strategy,
    run: Run,
    held: Run,
    m: Market,
    at: datetime,
    settings: Settings,
) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Report excess over the market's main competitor as a non-gating check (#961).

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategy: The strategy.
        run: The strategy's run.
        held: The primary benchmark run already simulated for the verdict.
        m: The strategy's market.
        at: When the evaluation is made.
        settings: The venue, capital and tax regime.

    Returns:
        A metric dict and a non-gating check tuple, or both empty when no competitor applies
        or its prices are absent from ``records``.
    """
    from open_familyoffice.harness_checks import _excess  # a cycle

    comp = competitor(registry, strategy)
    if comp is None:
        return {}, ()
    # Reuse the already-simulated benchmark run when it matches the competitor.
    same = comp == strategy.benchmark or (strategy.benchmark is None
                                          and strategy.tickers == (comp,))  # fmt: skip
    comp_run = held if same else _single_run(registry, records, comp, m, at, settings,
                                             strategy.horizon)  # fmt: skip
    if comp_run is None:
        return {}, ()
    gap = _excess(run, comp_run, settings)
    check = Check(
        "competitor",
        gap > 0,
        f"{WARNING} (#961): its mean excess over {comp} is {gap:.6f} a period",
    )
    return {"excess over competitor": Estimate(gap)}, (check,)


def side_reports(registry: Registry, records: Records, strategy: Strategy, run: Run,
                 runs: Sequence[Run], m: Market, at: datetime,
                 settings: Settings) -> tuple[dict[str, Estimate], tuple[Check, ...]]:  # fmt: skip
    """The reports beside the verdict: the main competitor (#961) and the 1/N run (#1184).

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategy: The strategy.
        run: The strategy's run.
        runs: The benchmark runs already simulated for the verdict (:func:`named_runs`).
        m: The strategy's market.
        at: When the evaluation is made.
        settings: The venue, capital and tax regime.

    Returns:
        Both reports' metrics and non-gating checks, together.
    """
    from open_familyoffice.one_over_n import report  # it imports this module

    cm, cc = competitor_report(registry, records, strategy, run, runs[0], m, at, settings)
    nm, nc = report(runs, list(strategy.tickers), m)
    return cm | nm, cc + nc
