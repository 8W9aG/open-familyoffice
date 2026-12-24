"""Diagnostics, placebos, grids, and curves for ``crypto-range-breakout-channel`` (#2963).

Split from ``scripts/range_breakout_channel_study.py`` so each script stays well below the
repository line limit.
"""

from __future__ import annotations

import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402
import range_breakout_channel_model as rbm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice.costs import cash  # noqa: E402
from open_familyoffice.costs.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.harness_checks import _after_tax  # noqa: E402

SPLIT_DATE = "2023-04-18"
SPANS = (
    ("pre-source", "2015-01-01", SPLIT_DATE),
    ("post-source", "2023-04-19", "2026-12-31"),
)
REGIMES = (
    ("2017 bull", "2017-01-01", "2017-12-31"),
    ("2018 bear", "2018-01-01", "2018-12-31"),
    ("Covid crash", "2020-02-15", "2020-03-31"),
    ("2020-2021 bull", "2020-04-01", "2021-11-10"),
    ("2022 bear", "2021-11-11", "2022-12-31"),
    ("2023-2025 cycle", "2023-04-19", "2025-12-31"),
    ("2026 pullback", "2026-01-01", "2026-12-12"),
)
DRAWS = 1000
SHIFTS = 100
SEED = 0
CURVE_NAMES = ("rule", "control-qtr", "bh", "parent", "no-drift", "btc")
WINDOW_GRID = ((20, 5), (40, 10), (60, 15), (90, 22), (120, 30))
SMOOTH_GRID = (1, 5, 10, 15, 20, 30)
FEE_BPS = (90, 60, 40, 25, 10, 0)


def flat_fee_model(bps: float) -> CostModel:
    """Return a Coinbase cost model with a flat ``bps`` proportional fee.

    Args:
        bps: Fee rate in basis points per fill.

    Returns:
        Updated cost model.
    """
    rate = bps / 10_000.0
    return replace(
        VENUES["coinbase-advanced-us"],
        fee=lambda price, quantity, _maker: abs(price * quantity) * rate,
    )


def daily_exposures(run: Run) -> list[float]:
    """Per-day gross exposure ``sum(|w|)`` for each period in ``run``.

    Args:
        run: Simulated run.

    Returns:
        Daily gross exposures.
    """
    return [sum(abs(w) for w in h.values()) for h in run.held]


def exposure(run: Run) -> float:
    """Mean daily gross exposure ``sum(|w|)`` over a run.

    Args:
        run: Simulated run.

    Returns:
        Mean gross exposure.
    """
    return sum(daily_exposures(run)) / len(run.held)


def align_signal(
    all_times: Sequence[str],
    flags: Sequence[bool | None],
    target_times: Sequence[str],
) -> tuple[list[bool], list[bool]]:
    """Align a per-bar signal onto ``target_times`` with a 1-bar feed lag.

    Args:
        all_times: Full chronological bar timestamps.
        flags: Boolean signal per bar, or ``None`` during warm-up.
        target_times: Decision timestamps to align onto.

    Returns:
        ``(active, defined)`` boolean lists aligned to ``target_times``.
    """
    by_t = dict(zip(all_times[1:], flags[:-1], strict=True))
    active = [bool(by_t[t]) if by_t.get(t) is not None else False for t in target_times]
    defined = [by_t.get(t) is not None for t in target_times]
    return active, defined


def coin_lines(lab: Any, bills: Sequence[float]) -> list[dict[str, Any]]:  # pragma: no cover
    """Pre-cost signal diagnostics per coin across full sample, pre-source, and post-source.

    Args:
        lab: Loaded study lab.
        bills: Daily Treasury bill returns.

    Returns:
        List of ``coin_signal`` result rows.
    """
    out: list[dict[str, Any]] = []
    run_times = lab.rule.times
    for ticker in lab.unit.tickers:
        closes = lab.m.closes[ticker]
        idx = [
            i
            for i, (t0, t1) in enumerate(zip(lab.m.times[:-1], lab.m.times[1:], strict=True))
            if t0 in closes and t1 in closes and lab.defined_mask[ticker][i]
        ]
        coin_r = [closes[lab.m.times[i + 1]] / closes[lab.m.times[i]] - 1.0 for i in idx]
        sig = [lab.rule_signals[ticker][i] for i in idx]
        psig = [lab.parent_signals[ticker][i] for i in idx]
        bs, ts = [bills[i] for i in idx], [run_times[i] for i in idx]
        for label, start, end in (("all", "2015-01-01", "2026-12-31"), *SPANS):
            sub = [j for j, t in enumerate(ts) if start <= t[:10] <= end]
            r_s, b_s = [coin_r[j] for j in sub], [bs[j] for j in sub]
            for name, arr in (("channel", sig), ("parent", psig)):
                out.append({
                    "experiment": "coin_signal", "ticker": ticker, "span": label, "rule": name,
                    **rbm.coin_signal_stats(r_s, [arr[j] for j in sub], b_s),
                })  # fmt: skip
    return out


def _placebo_signals(
    n: int,
    defined_idx: Mapping[str, list[int]],
    picked: Mapping[str, Sequence[bool]],
) -> dict[str, list[bool]]:
    """Expand per-coin defined-window boolean draws onto the full ``n``-bar calendar.

    Args:
        n: Total number of decision bars.
        defined_idx: Indices where each coin's signal is defined.
        picked: Boolean draw per coin aligned to ``defined_idx``.

    Returns:
        Full-length boolean signal mapping per coin.
    """
    out: dict[str, list[bool]] = {}
    for t, idx in defined_idx.items():
        full = [False] * n
        for pos, flag in zip(idx, picked[t], strict=True):
            full[pos] = flag
        out[t] = full
    return out


def _run_shifts(
    lab: Any,
    defined_idx: Mapping[str, list[int]],
    defined_sig: Mapping[str, list[bool]],
    bills: Sequence[float],
) -> tuple[list[float], list[float]]:  # pragma: no cover (harness)
    """Evaluate synchronous circular time-shifts through both costed and gross harness.

    Args:
        lab: Loaded study lab.
        defined_idx: Indices where each coin's signal is defined.
        defined_sig: Observed boolean signal per coin over ``defined_idx``.
        bills: Daily Treasury bill returns.

    Returns:
        ``(net_sharpes, gross_sharpes)`` across all shift offsets.
    """
    n = len(lab.times)
    # Shift each coin proportionally within its defined window to keep cross-coin synchrony.
    offsets = rbm.circular_shifts(n, SHIFTS)
    net_sr, gross_sr = [], []
    bar = Progress("circular time shifts", len(offsets))
    for off in offsets:
        picked = {
            t: rbm.apply_shift(defined_sig[t], max(1, round(off * len(defined_idx[t]) / n)))
            for t in lab.unit.tickers
        }
        w = rbm.weights_from_signals(lab.times, _placebo_signals(n, defined_idx, picked), cap=0.5)
        net_sr.append(
            cm.risk(list(lab.run(dm.fixed(w)).returns), bills, dd_se=False)["excess_sharpe"]
        )
        gross_sr.append(
            cm.risk(list(lab.run(dm.fixed(w), gross=True).returns), bills, dd_se=False)[
                "excess_sharpe"
            ]
        )
        bar.step()
    return net_sr, gross_sr


def placebo_line(
    lab: Any,
    runs: Mapping[str, Run],
    bills: Sequence[float],
) -> dict[str, Any]:  # pragma: no cover (harness)
    """Spell-preserving random gates and circular time-shifts through the full harness.

    Args:
        lab: Loaded study lab.
        runs: Mapping of named simulated runs.
        bills: Daily Treasury bill returns.

    Returns:
        Single ``placebo`` result dictionary.
    """
    tickers, n = list(lab.unit.tickers), len(lab.times)
    defined_idx = {t: [i for i, ok in enumerate(lab.defined_mask[t]) if ok] for t in tickers}
    defined_sig = {t: [lab.rule_signals[t][i] for i in defined_idx[t]] for t in tickers}
    shuffled = {
        t: rbm.shuffle_spells(defined_sig[t], DRAWS, SEED + 1 + k) for k, t in enumerate(tickers)
    }
    rule_sr = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    rule_g = cm.risk(list(runs["rule-gross"].returns), bills, dd_se=False)["excess_sharpe"]
    ctrl = list(runs["control-qtr"].returns)
    rule_gap = mm.log_gap(list(runs["rule"].returns), ctrl)
    bar = Progress("spell-preserving random gates", DRAWS)  # (#1120)
    sharpes, g_sharpes, gaps, turnovers = [], [], [], []
    for d in range(DRAWS):
        picked = {t: shuffled[t][d] for t in tickers}
        w = rbm.weights_from_signals(lab.times, _placebo_signals(n, defined_idx, picked), cap=0.5)
        run, g_run = lab.run(dm.fixed(w)), lab.run(dm.fixed(w), gross=True)
        sharpes.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
        g_sharpes.append(cm.risk(list(g_run.returns), bills, dd_se=False)["excess_sharpe"])
        gaps.append(mm.log_gap(list(run.returns), ctrl))
        turnovers.append(run.turnover)
        bar.step()
    shifted_sr, shifted_g = _run_shifts(lab, defined_idx, defined_sig, bills)
    return {
        "experiment": "placebo", "draws": DRAWS, "seed": SEED + 1, "shifts": len(shifted_sr),
        "sharpe": rule_sr, "gross_sharpe": rule_g, "log_gap": rule_gap,
        "mean_turnover": statistics.fmean(turnovers),
        "sharpes": dm.rank_share(rule_sr, sharpes),
        "gross_sharpes": dm.rank_share(rule_g, g_sharpes),
        "gaps": dm.rank_share(rule_gap, gaps),
        "shifted": dm.rank_share(rule_sr, shifted_sr),
        "shifted_gross": dm.rank_share(rule_g, shifted_g),
        "shifted_values": [round(s, 5) for s in shifted_sr],
        "values": [[round(s, 5), round(g, 5)] for s, g in zip(sharpes, gaps, strict=True)],
    }  # fmt: skip


def year_and_regime_lines(
    runs: Mapping[str, Run],
    bills: Sequence[float],
) -> list[dict[str, Any]]:  # pragma: no cover (harness)
    """Calendar years, leave-one-year-out jackknife, and crypto market regimes.

    Args:
        runs: Mapping of named simulated runs.
        bills: Daily Treasury bill returns.

    Returns:
        List of ``year``, ``jackknife``, and ``regime`` result rows.
    """
    run_times = runs["rule"].times
    keys = ("rule", "control-qtr", "bh", "parent", "no-drift")
    subset = {k: list(runs[k].returns) for k in keys}
    exps = {k: daily_exposures(runs[k]) for k in ("rule", "control-qtr", "bh", "parent")}
    out: list[dict[str, Any]] = [
        {"experiment": "year", **row} for row in rbm.calendar_years(run_times, subset, bills, exps)
    ]
    out.append({
        "experiment": "jackknife",
        "against_bh": rbm.leave_one_year_out(run_times, subset["rule"], subset["bh"], bills),
        "against_control": rbm.leave_one_year_out(
            run_times, subset["rule"], subset["control-qtr"], bills
        ),
    })  # fmt: skip
    for label, start, end in REGIMES:
        idx = [i for i, t in enumerate(run_times) if start <= t[:10] <= end]
        bs = [bills[i] for i in idx]
        row: dict[str, Any] = {
            "experiment": "regime", "label": label, "start": start, "end": end,
            "days": len(idx), "runs": {},
        }  # fmt: skip
        for name in keys:
            got = cm.risk([subset[name][i] for i in idx], bs, dd_se=False)
            row["runs"][name] = {
                "total": got["total"], "excess_sharpe": got["excess_sharpe"],
                "max_dd": got["max_dd"],
                "exposure": statistics.fmean(daily_exposures(runs[name])[i] for i in idx),
            }  # fmt: skip
        out.append(row)
    return out


def grid_and_fee_lines(
    lab: Any, bills: Sequence[float]
) -> list[dict[str, Any]]:  # pragma: no cover
    """Diagnostic parameter sensitivity (channel N, smoothing S) and fee sensitivity.

    Args:
        lab: Loaded study lab.
        bills: Daily Treasury bill returns.

    Returns:
        List of ``grid`` and ``fee_sensitivity`` result rows.
    """
    out: list[dict[str, Any]] = []
    pairs = sorted(
        {(n, s, "channel_sweep") for n, s in WINDOW_GRID}
        | {(60, s, "smooth_sweep") for s in SMOOTH_GRID}
    )
    bar = Progress("diagnostic parameter grid", len(pairs))
    for channel, smooth, kind in pairs:
        sigs = {
            t: align_signal(
                *lab.all_closes[t][:1],
                rbm.channel_signal(lab.all_closes[t][1], channel, smooth),
                lab.times,
            )[0]
            for t in lab.unit.tickers
        }
        w = rbm.weights_from_signals(lab.times, sigs, cap=0.5)
        net, gross = lab.run(dm.fixed(w)), lab.run(dm.fixed(w), gross=True)
        nr, gr = (
            cm.risk(list(net.returns), bills, dd_se=False),
            cm.risk(list(gross.returns), bills, dd_se=False),
        )
        out.append({
            "experiment": "grid", "kind": kind, "channel": channel, "smooth": smooth,
            "registered": channel == 60 and smooth == 15, "net_sharpe": nr["excess_sharpe"],
            "gross_sharpe": gr["excess_sharpe"], "a_year": nr["a_year"], "max_dd": nr["max_dd"],
            "exposure": exposure(net), "turnover": net.turnover,
        })  # fmt: skip
        bar.step()
    w_rule = rbm.weights_from_signals(lab.times, lab.rule_signals, cap=0.5)
    m_flat = replace(lab.m, fees={})
    for bps in FEE_BPS:
        run = lab.run(dm.fixed(w_rule), market=m_flat, venue=flat_fee_model(float(bps)))
        got = cm.risk(list(run.returns), bills, dd_se=False)
        out.append({
            "experiment": "fee_sensitivity", "fee_bps": bps, "with_spreads": True,
            "excess_sharpe": got["excess_sharpe"], "a_year": got["a_year"],
            "max_dd": got["max_dd"], "turnover": run.turnover,
        })  # fmt: skip
    return out


def curves_and_paper_trade(
    lab: Any,
    runs: Mapping[str, Run],
    bills: Sequence[float],
) -> list[dict[str, Any]]:  # pragma: no cover (harness)
    """Weekly wealth curves and paper-trading length requirements (paper-trading-length).

    Args:
        lab: Loaded study lab.
        runs: Mapping of named simulated runs.
        bills: Daily Treasury bill returns.

    Returns:
        List containing the ``curves`` row and ``paper_trade`` rows.
    """
    times = runs["rule"].times
    out: list[dict[str, Any]] = [
        {"experiment": "curves", **{k: cm.weekly(times, runs[k].returns) for k in CURVE_NAMES}}
    ]
    sr = {k: cm.risk(list(runs[k].returns), bills, dd_se=False)["excess_sharpe"]
          for k in ("rule", "bh", "control-qtr", "parent")}  # fmt: skip
    post_i = [i for i, t in enumerate(times) if t[:10] > SPLIT_DATE]
    post_b = [bills[i] for i in post_i]
    post_sr = {
        k: cm.risk([runs[k].returns[i] for i in post_i], post_b, dd_se=False)["excess_sharpe"]
        for k in ("rule", "bh")
    }
    at = {
        k: cash.excess_sharpe(_after_tax(runs[k], lab.settings, runs[k].short), bills).value
        * math.sqrt(rbm.ANN)
        for k in ("rule", "bh", "control-qtr")
    }
    cases = (
        ("rule over bills (full)", sr["rule"]),
        ("rule over bills (post-Carver)", post_sr["rule"]),
        ("rule over control-qtr (pre-tax)", sr["rule"] - sr["control-qtr"]),
        ("rule over bh (pre-tax)", sr["rule"] - sr["bh"]),
        ("rule over bh (post-Carver)", post_sr["rule"] - post_sr["bh"]),
        ("rule over bh (UK after-tax)", at["rule"] - at["bh"]),
        ("rule over control-qtr (UK after-tax)", at["rule"] - at["control-qtr"]),
        ("rule over parent (pre-tax)", sr["rule"] - sr["parent"]),
    )
    for span, gap in cases:
        out.append({
            "experiment": "paper_trade", "span": span, "sharpe": gap,
            "years": cm.paper_trade_years(gap) if gap > 0 else None,
        })  # fmt: skip
    return out


def cost_lines(
    runs: Mapping[str, Run], bills: Sequence[float]
) -> list[dict[str, Any]]:  # pragma: no cover
    """Gross vs net Sharpe, cost share, and turnover decomposition for key runs.

    Args:
        runs: Mapping of named simulated runs (including ``-gross`` twins).
        bills: Daily Treasury bill returns.

    Returns:
        List of ``costs`` result rows.
    """
    out: list[dict[str, Any]] = []
    for name in ("rule", "parent", "no-cap", "no-drift", "control-qtr", "control-daily", "bh"):
        gross_r, net_r = list(runs[f"{name}-gross"].returns), list(runs[name].returns)
        g_sr = cash.excess_sharpe(gross_r, bills).value * math.sqrt(rbm.ANN)
        n_sr = cash.excess_sharpe(net_r, bills).value * math.sqrt(rbm.ANN)
        out.append({
            "experiment": "costs", "name": name, **cm.cost_share(gross_r, net_r),
            "gross_excess_sharpe": g_sr, "net_excess_sharpe": n_sr,
            "excess_sharpe_share": (g_sr - n_sr) / g_sr if g_sr > 0 else 0.0,
            "turnover": runs[name].turnover, "total_cost": runs[name].costs,
        })  # fmt: skip
    return out
