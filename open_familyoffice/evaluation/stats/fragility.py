"""Crisis-window fragility probe for the stress report (#448).

Implements Taleb and Douady's model-free fragility heuristic (``docs/literature/antifragile.md``).
For each crisis in :data:`stress.CRISES` that a run reaches, the probe reruns the strategy.
It scales each period's price move by ``1 - Δ``, ``1``, and ``1 + Δ``.
The policy sees only the scaled past through the harness's feed.

The metric is the second difference of window wealth change:
``(R(1 - Δ) + R(1 + Δ)) / 2 - R(1)``, as a share of capital. It is negative for a concave,
fragile strategy, positive for a convex strategy, and near zero for linear buy-and-hold.
It is reported beside drawdown and CVaR without changing the verdict.

Limits:
- The probe only reaches crises present in the record. Taleb and Douady note that tail
  estimates fail when probability nears ``1 / sample size``.
- A small ``Δ`` can show local antifragility while hiding global fragility, so the probe
  reports two step sizes (:data:`DELTAS`).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.stress import CRISES
from open_familyoffice.schedule import finest

if TYPE_CHECKING:
    from open_familyoffice.evaluation.benchmarks import Policy
    from open_familyoffice.evaluation.harness import Market, Records, Run, Settings
    from open_familyoffice.strategies import Targets
    from open_familyoffice.units import Portfolio, Registry, Source, Strategy

DELTAS = (0.25, 0.5)  # two step sizes to surface local-versus-global curvature (#448)
FLOOR = 1e-6  # positive floor on (1 + scale * move) so scaled closes never hit 0
_OHLC = ("Open", "High", "Low", "Close")


def priced(sm: Market, policy: Policy) -> Policy:
    """A policy on a crisis market, with no target on a ticker that has no close there (#1393).

    A ticker whose prices ended before the crisis has no close in its market. In the main run,
    ``fills.tradable`` drops such a target. So the probe drops it too, and its run makes the
    same choices as the main run.

    Args:
        sm: The scaled crisis market.
        policy: The strategy's or the portfolio's policy.

    Returns:
        The policy, without those targets.
    """

    def kept(now: datetime, weights: dict[str, float]) -> dict[str, float]:
        """The policy's targets on tickers that the crisis market prices.

        Args:
            now: The time.
            weights: The drifted weights.

        Returns:
            The targets.
        """
        return {t: w for t, w in policy(now, weights).items() if sm.closes.get(t)}

    return kept


def scale_market(m: Market, start: int, end: int, scale: float) -> Market:
    """Slice ``m`` to ``m.times[start : end + 1]`` and scale each ticker's moves by ``scale``.

    The first priced bar in the slice anchors each ticker's level. Every later period's
    close-to-close return scales by ``scale``, clamped above :data:`FLOOR` - 1. Bar highs
    and lows scale by the same factor as their close.

    Args:
        m: The full market.
        start: Index of the anchor bar before the crisis window's first period.
        end: Index of the last bar in the crisis window.
        scale: Move multiplier (``1.0`` leaves prices unchanged).

    Returns:
        The sliced, scaled market.
    """
    sub_times = m.times[start : end + 1]
    if scale == 1.0:
        closes = {
            ticker: {t: cs[t] for t in sub_times if t in cs} for ticker, cs in m.closes.items()
        }
        return replace(m, times=sub_times, closes=closes)
    # Walk sub_times in order so each period's close-to-close move scales from the anchor bar.
    closes, highs, lows = {}, {}, {}
    for ticker, cs in m.closes.items():
        scaled_c: dict[datetime, float] = {}
        scaled_h: dict[datetime, float] = {}
        scaled_l: dict[datetime, float] = {}
        src_h, src_l = m.highs.get(ticker, {}), m.lows.get(ticker, {})
        prev: tuple[float, float] | None = None
        for t in sub_times:
            if t not in cs:
                continue
            raw = cs[t]
            if prev is None:
                new_c = raw
            else:
                prev_raw, prev_scaled = prev
                new_c = prev_scaled * max(1.0 + scale * (raw / prev_raw - 1.0), FLOOR)
            scaled_c[t] = new_c
            ratio = new_c / raw
            if t in src_h:
                scaled_h[t] = src_h[t] * ratio
            if t in src_l:
                scaled_l[t] = src_l[t] * ratio
            prev = (raw, new_c)
        closes[ticker] = scaled_c
        if scaled_h:
            highs[ticker] = scaled_h
        if scaled_l:
            lows[ticker] = scaled_l
    return replace(m, times=sub_times, closes=closes, highs=highs, lows=lows)


def _scale_lines(
    lines: Sequence[dict[str, Any]], first: str, last: str, scale: float
) -> list[dict[str, Any]]:
    """Scale one ticker's raw OHLC records inside ``[first, last]`` while keeping prior bars.

    Args:
        lines: Stored price lines for one ticker, oldest first.
        first: Crisis window start date (``YYYY-MM-DD``).
        last: Crisis window end date (``YYYY-MM-DD``).
        scale: Move multiplier.

    Returns:
        Lines up to ``last``, with OHLC fields scaled inside ``[first, last]``.
    """
    out: list[dict[str, Any]] = []
    prev: tuple[float, float] | None = None
    # Keep pre-crisis bars untouched so lookback signals enter the crisis from true history.
    for line in lines:
        day = line["time"][:10]
        if day > last:
            continue
        vals = line["values"]
        raw = vals.get("Close")
        if day < first or raw is None or raw <= 0:
            out.append(line)
            if raw is not None and raw > 0:
                val = float(raw)
                prev = (val, val)
            continue
        if prev is None:
            out.append(line)
            val = float(raw)
            prev = (val, val)
            continue
        prev_raw, prev_scaled = prev
        split = float(vals.get("Splits") or 1.0)
        move = (float(raw) * split) / prev_raw - 1.0
        new_c = prev_scaled * max(1.0 + scale * move, FLOOR) / split
        ratio = new_c / float(raw)
        scaled_vals = {k: (v * ratio if k in _OHLC else v) for k, v in vals.items()}
        out.append({**line, "values": scaled_vals})
        prev = (float(raw), new_c)
    return out


def scale_records(
    records: Records, price_sources: set[Source], first: str, last: str, scale: float
) -> dict[Source, Sequence[dict[str, Any]]]:
    """Scale only price sources inside ``[first, last]``; leave all other series untouched.

    Args:
        records: Stored series keyed by source.
        price_sources: Ticker price sources to scale.
        first: Crisis window start date (``YYYY-MM-DD``).
        last: Crisis window end date (``YYYY-MM-DD``).
        scale: Move multiplier.

    Returns:
        Records mapping with scaled price sources and shared non-price references.
    """
    if scale == 1.0:
        return dict(records)
    return {
        src: (_scale_lines(lines, first, last, scale) if src in price_sources else lines)
        for src, lines in records.items()
    }


def _window_wealth(run: Run) -> float:
    """Compounded wealth multiple over a crisis sub-window run.

    Args:
        run: The sub-window run.

    Returns:
        Final wealth over initial wealth.
    """
    return math.prod(1.0 + r for r in run.returns)


def probe(
    run: Run,
    m: Market,
    records: Records,
    price_sources: set[Source],
    rerun: Callable[[Market, Records], Run],
    deltas: Sequence[float] = DELTAS,
) -> dict[str, Estimate]:
    """Run the Taleb–Douady fragility probe on every crisis window ``run`` reaches (#448).

    Args:
        run: The original unscaled run.
        m: The original market.
        records: The original stored records.
        price_sources: Ticker price sources whose records should scale with ``m``.
        rerun: Callback executing the strategy or portfolio on a scaled ``(Market, Records)``.
        deltas: Step sizes ``Δ`` to test; defaults to :data:`DELTAS`.

    Returns:
        Second-difference fragility estimates keyed ``"<crisis> (Δ=<d>): fragility"``.
    """
    out: dict[str, Estimate] = {}
    for name, first, last in CRISES:
        periods = [i for i, end in enumerate(run.times) if first <= end[:10] <= last]
        if not periods:
            continue
        lo, hi = periods[0], periods[-1] + 1
        # Share the unscaled baseline across all deltas for this crisis window.
        base = _window_wealth(
            rerun(
                scale_market(m, lo, hi, 1.0),
                scale_records(records, price_sources, first, last, 1.0),
            )
        )
        for delta in deltas:
            down = _window_wealth(
                rerun(
                    scale_market(m, lo, hi, 1.0 - delta),
                    scale_records(records, price_sources, first, last, 1.0 - delta),
                )
            )
            up = _window_wealth(
                rerun(
                    scale_market(m, lo, hi, 1.0 + delta),
                    scale_records(records, price_sources, first, last, 1.0 + delta),
                )
            )
            out[f"{name} (Δ={delta:g}): fragility"] = Estimate((down + up) / 2.0 - base)
    return out


def for_strategy(
    run: Run,
    m: Market,
    records: Records,
    registry: Registry,
    strategy: Strategy,
    targets: Targets,
    settings: Settings,
) -> dict[str, Estimate]:
    """Run :func:`probe` for one evaluated strategy (#448).

    Args:
        run: The strategy's unscaled run.
        m: Its market.
        records: Stored series records.
        registry: The registry.
        strategy: The strategy being evaluated.
        targets: Its ``targets`` callable.
        settings: Harness evaluation settings.

    Returns:
        Crisis fragility metrics, or empty when no crisis window is reached.
    """
    from open_familyoffice.evaluation.harness import simulate, strategy_policy

    # Rebuild the policy on each scaled record set so the feed exposes only the scaled past.
    price_sources = {
        registry.tickers[t].price_in(records) for t in (*strategy.tickers, *strategy.reads)
    }

    def rerun(sm: Market, sr: Records) -> Run:
        """Simulate the strategy on a scaled crisis market and record set.

        Args:
            sm: The scaled crisis market.
            sr: The scaled records up to the crisis end.

        Returns:
            The sub-window run.
        """
        pol = priced(sm, strategy_policy(registry, strategy, sr, targets, settings.feed))
        return simulate(
            sm,
            pol,
            settings.venue,
            settings.capital,
            strategy.horizon,
            maker=settings.maker,
            max_gross=strategy.leverage,
        )

    return probe(run, m, records, price_sources, rerun)


def for_portfolio(
    run: Run,
    m: Market,
    records: Records,
    registry: Registry,
    portfolio: Portfolio,
    targets_of: Mapping[str, Targets],
    settings: Settings,
) -> dict[str, Estimate]:
    """Run :func:`probe` for one evaluated portfolio (#448).

    Args:
        run: The portfolio's unscaled run.
        m: Its market.
        records: Stored series records.
        registry: The registry.
        portfolio: The portfolio being evaluated.
        targets_of: Each held strategy's ``targets`` callable.
        settings: Harness evaluation settings.

    Returns:
        Crisis fragility metrics, or empty when no crisis window is reached.
    """
    from open_familyoffice.evaluation.harness import simulate
    from open_familyoffice.portfolios import combined
    from open_familyoffice.strategies import DailyBars

    # Rebuild the combined policy on each scaled record set so every holding sees scaled past.
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    horizon = finest([s.horizon for s in held])
    price_sources = {
        registry.tickers[t].price_in(records) for s in held for t in (*s.tickers, *s.reads)
    }
    # A slower member's daily copy of a price series is scaled too (#2614).
    price_sources |= {d for s in price_sources if (d := DailyBars(s.dataset, s.symbol)) in records}

    def rerun(sm: Market, sr: Records) -> Run:
        """Simulate the portfolio on a scaled crisis market and record set.

        Args:
            sm: The scaled crisis market.
            sr: The scaled records up to the crisis end.

        Returns:
            The sub-window run.
        """
        pol = priced(sm, combined(registry, portfolio, sr, targets_of, settings.feed,
                                  closes=sm.closes))  # fmt: skip
        return simulate(sm, pol, settings.venue, settings.capital, horizon,
                        max_gross=max(s.leverage for s in held))  # fmt: skip

    return probe(run, m, records, price_sources, rerun)
