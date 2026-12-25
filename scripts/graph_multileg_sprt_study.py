"""Controlled empirical study of causality-graph multi-legged trades with SPRT sizing (#3039).

Extracts 20 pre-registered multi-legged motifs from ``all-2020-01-01.jsonl``. Simulates every
motif strictly out-of-time from 2020-01-02 through
``open_familyoffice.evaluation.harness.simulate``.
Compares five arms per motif and as a 20-motif portfolio against 50 circular-shift controls.
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from graph_multileg_sprt_helpers import (  # noqa: E402
    BUILD_DATE,
    GRAPH_CACHE,
    DateMap,
)
from graph_multileg_sprt_helpers import (
    metrics_from_map as _metrics_from_map,
)
from graph_multileg_sprt_helpers import (
    placebo_stats as _placebo_stats,
)
from graph_multileg_sprt_helpers import (
    portfolio_metrics as _portfolio_metrics,
)
from graph_multileg_sprt_helpers import (
    run_to_date_map as _run_to_date_map,
)
from graph_multileg_sprt_helpers import (
    select_study_motifs as _select_study_motifs,
)

from open_familyoffice import units
from open_familyoffice.costs import cash, costs, futures, fxcarry
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.evaluation.harness import CAPITAL, Market, Run, market, simulate
from open_familyoffice.fees import venues as fee_venues
from open_familyoffice.research.graph_motifs import MultiLegMotif
from open_familyoffice.schedule import DAILY
from open_familyoffice.sizing.sprt import HELD, MIN_OBS, SPRTTracker
from open_familyoffice.storage.futures_rolls import own_times
from open_familyoffice.store import pullcache
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Source

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "graph-multileg-sprt" / "results.jsonl"
VOL_WINDOW = 63
PLANNED_SHARPE = 0.5
SEED = 3039
RANDOM_SHIFTS = 50
MIN_SHIFT = 20
EXPOSURE_TOL = 0.10
PER_YEAR_WEEKLY = 52.0
VENUE = "ibkr-us-stocks"
HORIZON = "weekly"
WORKERS = 8
ARMS = (
    "single_leg",
    "multileg_fixed",
    "multileg_sprt_smooth",
    "multileg_sprt_ramp",
    "multileg_sprt_stepped",
)
SPRT_MODES = ("smooth", "ramp", "stepped")
REGISTERED_FAMILY = (
    "graph-singleleg-fixed",
    "graph-multileg-fixed",
    "graph-multileg-sprt-smooth",
    "graph-multileg-sprt-stepped",
)
STORE_DIR = pullcache.CACHE / "graph-multileg-sprt-study"


def _pull_series(sources: Sequence[Source]) -> None:
    """Pull required daily series into the study store through the shared pullcache.

    Args:
        sources: Required data sources to pull.
    """
    from scripts.backtest import seed_cache

    store = Store(STORE_DIR)
    plan = {(src, DAILY): DAILY for src in set(sources)}
    pullcache.pull_through(store, pullcache.shared_store(pullcache.CACHE), fetchers.FETCHERS, plan,
                           datetime.now(UTC), seed=seed_cache)  # fmt: skip


def _build_market(
    registry: Registry,
    tickers: Sequence[str],
    records: Mapping[Source, Sequence[dict[str, Any]]],
    end: datetime,
) -> Market:
    """Build a Market trimmed to 73 bars before BUILD_DATE with real fees, rolls, and bills.

    Args:
        registry: Loaded unit registry.
        tickers: Tickers included in the market.
        records: Stored raw bar records keyed by source.
        end: Evaluation end timestamp.
    """
    ticker_recs = {tid: records.get(registry.tickers[tid].sources[0], ()) for tid in tickers}
    delays = {tid: BACKFILL.get(registry.tickers[tid].sources[0].dataset) for tid in tickers}
    m = market(ticker_recs, end, delays=delays)
    m = replace(m, cash=cash.bill_returns(records.get(RISK_FREE, ()), m.times))
    m = futures.priced(
        m,
        {t: registry.tickers[t].contract for t in tickers},
        own_times(registry, records, list(tickers)),
    )
    m = fxcarry.carried(m, registry, records)
    m = fee_venues.venued(m, registry)
    first_post = next((i for i, t in enumerate(m.times) if t.date() > BUILD_DATE), 0)
    trim = max(0, first_post - (VOL_WINDOW + 10))
    return replace(m, times=m.times[trim:])


def _series_close_map(records: Sequence[dict[str, Any]]) -> list[tuple[datetime, float]]:
    """Sorted list of (timestamp, value) from a price or FRED series.

    Args:
        records: Stored observation records for one series.
    """
    out = []
    for rec in records:
        vals = rec.get("values", {})
        val = vals.get("Close", vals.get("value"))
        if val is not None and math.isfinite(float(val)):
            out.append((datetime.fromisoformat(rec["time"]), float(val)))
    out.sort(key=lambda x: x[0])
    return out


def _signal_change(
    series: Sequence[tuple[datetime, float]], now: datetime, lag: int, is_fred: bool
) -> float | None:
    """Strictly causal lagged change of the signal series up to ``now``.

    Args:
        series: Chronological ``(timestamp, value)`` sequence.
        now: Decision timestamp.
        lag: Lookback lag in observations.
        is_fred: True to use first differences, False for percentage returns.
    """
    lo, hi = 0, len(series)
    while lo < hi:
        mid = (lo + hi) // 2
        if series[mid][0] <= now:
            lo = mid + 1
        else:
            hi = mid
    idx = lo - 1
    if idx < lag:
        return None
    v1, v0 = series[idx][1], series[idx - lag][1]
    if is_fred:
        return v1 - v0
    return (v1 / v0 - 1.0) if v0 > 0.0 else None


def _trailing_vol(
    closes: Mapping[datetime, float], times: Sequence[datetime], idx: int
) -> float | None:
    """Trailing 63-day return volatility strictly up to ``times[idx]``.

    Args:
        closes: Mapping from timestamp to close price.
        times: Ordered market timestamps.
        idx: Current index into ``times``.
    """
    if idx < VOL_WINDOW:
        return None
    rets: list[float] = []
    for k in range(idx - VOL_WINDOW + 1, idx + 1):
        p0, p1 = closes.get(times[k - 1]), closes.get(times[k])
        if p0 is None or p1 is None or p0 <= 0.0 or p1 <= 0.0:
            return None
        rets.append(p1 / p0 - 1.0)
    sd = statistics.stdev(rets)
    return sd if sd > 1e-12 else None


def _base_weights(
    m: Market,
    motif: MultiLegMotif,
    sig_series: Sequence[tuple[datetime, float]],
    is_fred: bool,
    *,
    single_leg: bool,
) -> dict[datetime, dict[str, float]]:
    """Precompute strictly causal unscaled target weights at every market timestamp.

    Args:
        m: Market containing closes and timestamps.
        motif: Extracted multi-legged graph motif.
        sig_series: Signal series observations.
        is_fred: True when signal series is a FRED series.
        single_leg: True for the unhedged target-only control.
    """
    out: dict[datetime, dict[str, float]] = {}
    tgt, hdg = motif.target_ticker, motif.hedge_ticker
    # Hold nothing on or before BUILD_DATE so every motif trades strictly out-of-time.
    for idx, ts in enumerate(m.times):
        if ts.date() <= BUILD_DATE:
            out[ts] = {}
            continue
        chg = _signal_change(sig_series, ts, motif.lag, is_fred)
        if chg is None or chg == 0.0:
            out[ts] = {}
            continue
        direction = 1.0 if (chg * motif.signal_sign) > 0.0 else -1.0
        if single_leg:
            out[ts] = {tgt: direction}
            continue
        v_t = _trailing_vol(m.closes[tgt], m.times, idx)
        v_h = _trailing_vol(m.closes[hdg], m.times, idx)
        if v_t is None or v_h is None:
            out[ts] = {}
            continue
        inv_t, inv_h = 1.0 / v_t, 1.0 / v_h
        denom = inv_t + inv_h
        out[ts] = {tgt: direction * (inv_t / denom), hdg: -direction * (inv_h / denom)}
    return out


def _run_sprt_arm(
    m: Market, base_w: Mapping[datetime, dict[str, float]], model: costs.CostModel, mode: str
) -> tuple[Run, list[tuple[datetime, float]]]:
    """Run one causal SPRT arm through harness.simulate and capture decision-time scales.

    Args:
        m: Market to simulate on.
        base_w: Precomputed unscaled base weights by timestamp.
        model: Base venue cost model.
        mode: SPRT mapping mode (smooth, ramp, or stepped).
    """
    tracker = SPRTTracker(
        annual_sharpe=PLANNED_SHARPE, mode=mode, min_obs=MIN_OBS, start=BUILD_DATE
    )
    # Record each post-build decision scale so circular-shift controls reuse the exact sequence.
    d_scales: list[tuple[datetime, float]] = []

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Apply causal SPRT scaling at rebalance time.

        Args:
            now: Current rebalance timestamp.
            _drifted: Prior drifted portfolio weights (unused).
        """
        w = base_w.get(now, {})
        prices = {t: m.closes[t][now] for t in m.closes if now in m.closes[t]}
        scaled = tracker.step(w, prices, now, PER_YEAR_WEEKLY)
        if now.date() > BUILD_DATE:
            d_scales.append((now, tracker.last_scale))
        return scaled

    return simulate(m, policy, model, CAPITAL, horizon=HORIZON), d_scales


def _run_shifted_controls(
    m: Market,
    base_w: Mapping[datetime, dict[str, float]],
    model: costs.CostModel,
    d_scales: Sequence[tuple[datetime, float]],
    rng: random.Random,
) -> tuple[list[float], list[float], list[dict[str, tuple[float, float, float, float]]]]:
    """Run exposure-matched circular-shift random-timing controls through harness.simulate.

    Args:
        m: Market to simulate on.
        base_w: Precomputed unscaled base weights by timestamp.
        model: Base venue cost model.
        d_scales: Realized ``(timestamp, scale)`` sequence from the SPRT arm.
        rng: Seeded random number generator for shift ordering.
    """
    n = len(d_scales)
    if n < 2 * MIN_SHIFT + 1:
        return [], [], []
    times_list = [t for t, _ in d_scales]
    scales_list = [s for _, s in d_scales]
    active = [1.0 if base_w.get(t) else 0.0 for t in times_list]
    real_exp = sum(s * a for s, a in zip(scales_list, active, strict=True)) / max(sum(active), 1.0)
    # Keep circular shifts at least MIN_SHIFT weeks away whose active exposure matches within 10%.
    shifts = list(range(MIN_SHIFT, n - MIN_SHIFT))
    rng.shuffle(shifts)
    sharpes, mdds, maps = [], [], []
    for k in shifts:
        if len(sharpes) >= RANDOM_SHIFTS:
            break
        shifted = [scales_list[(i - k) % n] for i in range(n)]
        exp = sum(s * a for s, a in zip(shifted, active, strict=True)) / max(sum(active), 1.0)
        if real_exp > 1e-6 and abs(exp - real_exp) / real_exp > EXPOSURE_TOL:
            continue
        smap = dict(zip(times_list, shifted, strict=True))

        def make_pol(
            sm: Mapping[datetime, float],
        ) -> Callable[[datetime, dict[str, float]], dict[str, float]]:
            def _pol(now: datetime, _d: dict[str, float]) -> dict[str, float]:
                w = base_w.get(now, {})
                fac = sm.get(now, 0.0)
                return {t: val * fac for t, val in w.items()} if (fac >= HELD and w) else {}

            return _pol

        run = simulate(m, make_pol(smap), model, CAPITAL, horizon=HORIZON)
        dm = _run_to_date_map(run, m.times)
        met = _metrics_from_map(dm)
        sharpes.append(met["sharpe"])
        mdds.append(met["max_drawdown"])
        maps.append(dm)
    return sharpes, mdds, maps


def _eval_one_motif(args: tuple[int, MultiLegMotif]) -> dict[str, Any]:  # long-function: worker
    """Worker evaluating all 5 arms and 50 random-timing shifts for a single motif.

    Args:
        args: Tuple of ``(1-based index, motif)``.
    """
    idx, motif = args
    registry = units.load()
    store = Store(STORE_DIR)
    ds, sym = motif.signal_source.split("/", 1)
    needed = {
        RISK_FREE,
        registry.tickers[motif.target_ticker].sources[0],
        registry.tickers[motif.hedge_ticker].sources[0],
        Source(ds, sym),
    }
    records = {src: store.records(src) for src in needed}
    end = datetime(2026, 12, 15, tzinfo=UTC)
    model = costs.VENUES[VENUE]
    rng = random.Random(SEED + idx)

    sig_series = _series_close_map(records[Source(ds, sym)])
    is_fred = ds == "fred"
    m_multi = _build_market(registry, [motif.target_ticker, motif.hedge_ticker], records, end)
    m_single = _build_market(registry, [motif.target_ticker], records, end)

    w_single = _base_weights(m_single, motif, sig_series, is_fred, single_leg=True)
    w_multi = _base_weights(m_multi, motif, sig_series, is_fred, single_leg=False)

    # Run single-leg, fixed multi-leg, and all three SPRT arms plus circular-shift controls.
    run_single = simulate(
        m_single, lambda now, _d: w_single.get(now, {}), model, CAPITAL, horizon=HORIZON
    )
    run_fixed = simulate(
        m_multi, lambda now, _d: w_multi.get(now, {}), model, CAPITAL, horizon=HORIZON
    )
    dm_single = _run_to_date_map(run_single, m_single.times)
    dm_fixed = _run_to_date_map(run_fixed, m_multi.times)
    sleeve_maps: dict[str, DateMap] = {"single_leg": dm_single, "multileg_fixed": dm_fixed}
    metrics = {
        "single_leg": _metrics_from_map(dm_single),
        "multileg_fixed": _metrics_from_map(dm_fixed),
    }
    placebo: dict[str, Any] = {}
    rand_maps: dict[str, list[DateMap]] = {}

    for mode in SPRT_MODES:
        arm = f"multileg_sprt_{mode}"
        run_s, d_scales = _run_sprt_arm(m_multi, w_multi, model, mode)
        dm = _run_to_date_map(run_s, m_multi.times)
        met = _metrics_from_map(dm)
        sleeve_maps[arm] = dm
        metrics[arm] = met
        sh_list, mdd_list, r_maps = _run_shifted_controls(m_multi, w_multi, model, d_scales, rng)
        rand_maps[mode] = r_maps
        placebo[mode] = _placebo_stats(
            met["sharpe"], met["max_drawdown"], sh_list, mdd_list, "n_shifts"
        )

    return {
        "idx": idx,
        "row": {
            "record": "motif",
            "motif_id": motif.motif_id,
            "kind": motif.kind,
            "signal_source": motif.signal_source,
            "target": motif.target_ticker,
            "hedge": motif.hedge_ticker,
            "sign": motif.signal_sign,
            "lag": motif.lag,
            "build_q": motif.score_q,
            "metrics": metrics,
            "placebo": placebo,
        },
        "sleeve_maps": sleeve_maps,
        "rand_maps": rand_maps,
    }


def main() -> None:  # long-function: study entry point
    """Run the 20-motif controlled study in parallel and write results.jsonl."""
    registry = units.load()
    motifs = _select_study_motifs(registry)
    print(f"Selected {len(motifs)} deterministic motifs from {GRAPH_CACHE.name}")

    needed: list[Source] = [RISK_FREE]
    for m in motifs:
        needed.append(registry.tickers[m.target_ticker].sources[0])
        needed.append(registry.tickers[m.hedge_ticker].sources[0])
        ds, sym = m.signal_source.split("/", 1)
        needed.append(Source(ds, sym))
    _pull_series(needed)

    # Fan out the 20 independent motif simulations across worker processes for reproducibility.
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(_eval_one_motif, list(enumerate(motifs, 1))))
    results.sort(key=lambda r: r["idx"])

    rows = [r["row"] for r in results]
    port_metrics = {a: _portfolio_metrics([r["sleeve_maps"][a] for r in results]) for a in ARMS}
    port_placebo: dict[str, Any] = {}
    for mode in SPRT_MODES:
        arm = f"multileg_sprt_{mode}"
        n_sh = min(len(r["rand_maps"][mode]) for r in results)
        r_mets = [
            _portfolio_metrics([r["rand_maps"][mode][j] for r in results]) for j in range(n_sh)
        ]
        port_placebo[mode] = _placebo_stats(
            port_metrics[arm]["sharpe"],
            port_metrics[arm]["max_drawdown"],
            [x["sharpe"] for x in r_mets],
            [x["max_drawdown"] for x in r_mets],
            "n_portfolios",
        )

    reg_family_rows = []
    for name in REGISTERED_FAMILY:
        bt = json.loads((ROOT / "backtests" / f"{name}.json").read_text())
        checks = {c["name"]: c for c in bt["checks"]}
        reg_family_rows.append(
            {
                "strategy": name,
                "verdict": bt["verdict"],
                "oracle_passed": checks["look-ahead oracle"]["passed"],
                "post_build": bt["out of sample"]["after"],
                "full_sample": bt["strategy, net"],
                "dsr_reason": checks["deflated Sharpe ratio"]["reason"],
                "position_reason": checks["position"]["reason"],
            }
        )

    rows.append(
        {
            "record": "portfolio",
            "n_motifs": len(motifs),
            "horizon": HORIZON,
            "build_date": BUILD_DATE.isoformat(),
            "metrics": port_metrics,
            "placebo": port_placebo,
        }
    )
    rows.append({"record": "registered_family", "strategies": reg_family_rows})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n")

    print("\n=== 20-MOTIF EQUAL-WEIGHT PORTFOLIO (POST-2020-01-01, WEEKLY REBALANCE) ===")
    for arm in ARMS:
        m = port_metrics[arm]
        print(
            f"  {arm:22s} | CAGR={m['cagr'] * 100:+6.2f}% | SR={m['sharpe']:+6.3f} | "
            f"MDD={m['max_drawdown'] * 100:+6.2f}% | Gross={m['mean_gross'] * 100:5.1f}%"
        )
    print("Portfolio random-timing placebos:", json.dumps(port_placebo, indent=2))


if __name__ == "__main__":
    main()
