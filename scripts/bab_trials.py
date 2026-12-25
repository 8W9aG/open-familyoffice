"""Construction trials, stress regimes and AQR comparison for BAB (#588).

Split out from ``scripts/bab_experiments.py`` to keep every module compact.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, datetime
from typing import Any

import bab_model as bm
import numpy as np

from open_familyoffice.costs.costs import VENUES, CostModel
from open_familyoffice.evaluation import benchmarks, betas
from open_familyoffice.evaluation.harness import CAPITAL, Market, Run, Settings, simulate
from open_familyoffice.evaluation.harness_checks import _excess
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.evaluation.verdict import Case, judge, mean_gross
from open_familyoffice.store.store import Store

SEED = 588  # fixed seed for StepM and bootstrap intervals (the issue number)
YEAR_DAYS = 365.25
FREE = CostModel("free", lambda *_a: 0.0, "https://example.org/", "2026-12-01", "checked")

# Construction trial grid recorded in trials.Ledger (#7, #586, #588).
TRIAL_SPECS = (
    bm.BabSpec("fp-baseline", window=252, min_days=200, lags=5, shrink=0.5, weighting="rank"),
    bm.BabSpec("fp-2014-shrink", window=252, min_days=200, lags=5, shrink=0.4, weighting="rank"),
    bm.BabSpec("fp-1y-unshrunk", window=252, min_days=200, lags=5, shrink=0.0, weighting="rank"),
    bm.BabSpec("fp-3y", window=756, min_days=500, lags=5, shrink=0.5, weighting="rank"),
    bm.BabSpec("fp-5y", window=1260, min_days=750, lags=5, shrink=0.5, weighting="rank"),
    bm.BabSpec("ols-1y", window=252, min_days=200, lags=0, shrink=0.5, weighting="rank"),
    bm.BabSpec("ols-5y-unshrunk", window=1260, min_days=750, lags=0, shrink=0.0, weighting="rank"),
    bm.BabSpec("equal-weight-bab", window=252, min_days=200, lags=5, shrink=0.5, weighting="equal"),
    bm.BabSpec("unlevered-1x", window=252, min_days=200, lags=5, shrink=0.5, weighting="unlevered"),
    bm.BabSpec("nmv-plain", window=1260, min_days=750, lags=0, shrink=0.0, weighting="plain"),
)

# Stress windows fixed before any run (#219, plus 2022 rate shock).
WINDOWS = (
    ("gfc_2008", "2008-09-01", "2009-03-31"),
    ("covid_2020", "2020-02-01", "2020-04-30"),
    ("rates_2022", "2022-01-01", "2022-10-31"),
)


def active_slice(run: Run) -> tuple[int, float]:
    """First period index with a non-empty position and the active span in years.

    Args:
        run: Simulated run.

    Returns:
        Start index (0-based in ``run.returns``) and span in years.
    """
    first = next((i for i, h in enumerate(run.held) if h), 0)
    t0 = datetime.fromisoformat(run.times[first])
    t1 = datetime.fromisoformat(run.times[-1])
    return first, max((t1 - t0).days / YEAR_DAYS, 1.0 / 12.0)


def simulate_bab(
    m: Market,
    schedule: dict[datetime, dict[str, float]],
    model: CostModel,
) -> Run:
    """Run a precomputed monthly BAB weight schedule through ``harness.simulate``.

    Args:
        m: Market.
        schedule: Mapping from monthly rebalance timestamps to target weights.
        model: Venue cost model.

    Returns:
        Simulated ``Run``.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Return precomputed monthly targets.

        Args:
            now: Current bar timestamp.
            _drifted: Unused drifted weights.

        Returns:
            Target weight mapping for ``now``.
        """
        return schedule.get(now, {})

    return simulate(m, policy, model, CAPITAL, horizon="monthly")


def trim_run(run: Run, start: int) -> Run:
    """Slice a ``Run`` from ``start`` onward so warm-up cash periods are excluded.

    Args:
        run: Full run.
        start: First active period index.

    Returns:
        Trimmed ``Run`` starting at ``start``.
    """
    return replace(
        run,
        times=run.times[start:],
        returns=run.returns[start:],
        held=run.held[start:],
        bills=run.bills[start:] if run.bills else (),
    )


def leverage_stats(run: Run) -> dict[str, float]:
    """Average long, short, gross, net and borrowed exposure across active periods.

    Args:
        run: Trimmed active run.

    Returns:
        Exposure summary metrics.
    """
    longs = [sum(w for w in h.values() if w > 0) for h in run.held]
    shorts = [sum(-w for w in h.values() if w < 0) for h in run.held]
    gross = [a + b for a, b in zip(longs, shorts, strict=True)]
    net = [a - b for a, b in zip(longs, shorts, strict=True)]
    return {
        "mean_long": statistics.fmean(longs),
        "mean_short": statistics.fmean(shorts),
        "mean_gross": statistics.fmean(gross),
        "mean_net": statistics.fmean(net),
        "mean_borrowed_netted": statistics.fmean(max(n - 1.0, 0.0) for n in net),
        "mean_borrowed_seg": statistics.fmean(max(a - 1.0, 0.0) for a in longs),
        "max_long": max(longs),
    }


def judge_trial(
    name: str,
    run: Run,
    cash_run: Run,
    settings: Settings,
    end: datetime,
    family_rows: list[list[float]] | None = None,
    variance: float = 0.0,
) -> dict[str, Any]:
    """Judge a trimmed BAB run under ``PROTOCOL_VERSION = 5`` with ``benchmark: cash``.

    Args:
        name: Trial id.
        run: Trimmed active BAB run.
        cash_run: Trimmed cash benchmark run on identical times.
        settings: Harness settings.
        end: Evaluation timestamp.
        family_rows: Other trials' returns on the same times (for multi-trial deflation).
        variance: Variance of family Sharpe ratios.

    Returns:
        Verdict, DSR, StepM passed flag, and excess after costs.
    """
    excess = _excess(run, cash_run, settings)
    rows = [*(family_rows or []), list(run.returns)]
    # Evaluate under PROTOCOL_VERSION 5 with cash_benchmark=True so StepM tests r - r_f.
    case = Case(
        "strategies",
        name,
        end.isoformat(),
        run.times[0],
        run.times[-1],
        rows,
        len(rows) - 1,
        variance,
        cash_run.returns,
        excess,
        oracle_caught=True,
        seed=SEED,
        lags=min(5, len(run.returns) - 1),
        block=min(5, len(run.returns)),
        pbo_blocks=None,
        exposure=mean_gross(run.held),
        cash_benchmark=True,
    )
    ev = judge(case)
    checks = {c.name: c.passed for c in ev.checks}
    return {
        "verdict": ev.verdict,
        "dsr": ev.metrics["dsr"].value,
        "psr": ev.metrics["psr"].value,
        "stepm_passed": checks.get("StepM", False),
        "excess_passed": checks.get("excess after costs and tax", False),
        "excess_daily": excess,
        "trials": len(rows),
    }


def _record_family(
    store: Store,
    universe: str,
    tickers: Sequence[str],
    m: Market,
    excess: dict[str, np.ndarray],
    mkt: np.ndarray,
    end: datetime,
) -> tuple[Ledger, str, dict[str, Run], dict[str, Run], dict[str, int]]:
    """Run and record every trial in :data:`TRIAL_SPECS` into a fresh ``Ledger``.

    Args:
        store: Scratch data store.
        universe: Universe slug.
        tickers: Universe tickers.
        m: Market.
        excess: Daily excess returns.
        mkt: Daily market excess returns.
        end: Evaluation timestamp.

    Returns:
        Ledger, family id, net runs, gross runs, and active start indices.
    """
    ibkr = VENUES["ibkr-us-stocks"]
    ledger_dir = store.root / "bab_ledger" / universe
    if ledger_dir.exists():
        for path in ledger_dir.rglob("*"):
            if path.is_file():
                path.unlink()
    ledger, family = Ledger(ledger_dir), f"bab-{universe}"
    runs, gross_runs, starts = {}, {}, {}
    # Record every variant into the ledger so DSR and StepM count all trials.
    for spec in TRIAL_SPECS:
        sched, _ = bm.precompute_schedule(m, tickers, excess, mkt, spec)
        net_r, gross_r = simulate_bab(m, sched, ibkr), simulate_bab(m, sched, FREE)
        st_idx, _ = active_slice(net_r)
        trimmed = trim_run(net_r, st_idx)
        runs[spec.name], gross_runs[spec.name], starts[spec.name] = (
            trimmed,
            trim_run(gross_r, st_idx),
            st_idx,
        )
        ledger.add(
            f"bab-{universe}-{spec.name}",
            list(zip(trimmed.times, trimmed.returns, strict=True)),
            end,
            family=family,
            parameters={"window": spec.window, "lags": spec.lags, "shrink": spec.shrink},
            choices={"universe": universe, "weighting": spec.weighting},
            agent="bab-experiments",
        )
    return ledger, family, runs, gross_runs, starts


def _alpha_vs_plain(
    trial_name: str,
    row: Sequence[float],
    nmv_row: Sequence[float],
    bills: Sequence[float],
    per_year: float,
) -> tuple[float, float]:
    """Annualised alpha and HAC t-statistic against Novy-Marx & Velikov plain BAB.

    Args:
        trial_name: Trial name.
        row: Trial returns on shared times.
        nmv_row: Plain NMV returns on shared times.
        bills: Bill returns on shared times.
        per_year: Trading periods per year.

    Returns:
        Annualised alpha and Newey-West t-statistic.
    """
    if trial_name == "nmv-plain":
        return 0.0, 0.0
    y_ex = [r - b for r, b in zip(row, bills, strict=True)]
    x_nmv = [r - b for r, b in zip(nmv_row, bills, strict=True)]
    fit = betas.regression(y_ex, [x_nmv], lags=5)
    return fit[0].value * per_year, (fit[0].value / fit[0].se if fit[0].se else 0.0)


def _trial_row(
    spec: bm.BabSpec,
    universe: str,
    r: Run,
    g: Run,
    cash_full: Run,
    start: int,
    shared: tuple[
        tuple[str, ...], list[list[float]], list[float], Run, list[float], float, float, int
    ],
    end: datetime,
) -> dict[str, Any]:
    """Assemble one construction-trial result row with single and deflated verdicts.

    Args:
        spec: Construction specification.
        universe: Universe slug.
        r: Trimmed net run.
        g: Trimmed gross run.
        cash_full: Full-span cash run.
        start: Active start index.
        shared: Tuple of shared times, matrix, bills, shared cash run, NMV row, per_yr, var, idx.
        end: Evaluation timestamp.

    Returns:
        Trial summary row for ``results.jsonl``.
    """
    times_s, matrix, bills_s, c_shared, nmv_row, per_yr, variance, i = shared
    ibkr = VENUES["ibkr-us-stocks"]
    bills_own = r.bills or (0.0,) * len(r.returns)
    yrs = (
        datetime.fromisoformat(r.times[-1]) - datetime.fromisoformat(r.times[0])
    ).days / YEAR_DAYS
    st_net, st_g = (
        bm.annual_stats(r.returns, bills_own, yrs),
        bm.annual_stats(g.returns, bills_own, yrs),
    )
    others = [matrix[j] for j in range(len(matrix)) if j != i]
    r_s = replace(r, times=times_s, returns=tuple(matrix[i]), held=r.held[-len(times_s) :])
    alpha_nmv, alpha_t = _alpha_vs_plain(spec.name, matrix[i], nmv_row, bills_s, per_yr)
    v1 = judge_trial(spec.name, r, trim_run(cash_full, start), Settings(ibkr), end)
    v_all = judge_trial(spec.name, r_s, c_shared, Settings(ibkr), end, others, variance)
    return {
        "experiment": "trial", "universe": universe, "trial": spec.name,
        "window": spec.window, "lags": spec.lags, "shrink": spec.shrink,
        "weighting": spec.weighting, "start": r.times[0][:10], "end": r.times[-1][:10],
        "gross_sharpe": st_g["sharpe_excess"], "gross_excess_ann": st_g["excess_ann"],
        "net_sharpe": st_net["sharpe_excess"], "net_excess_ann": st_net["excess_ann"],
        "net_t_stat": st_net["t_stat_nw"], "max_drawdown": st_net["max_drawdown"],
        "mean_gross_exposure": leverage_stats(r)["mean_gross"],
        "alpha_vs_nmv_ann": alpha_nmv, "alpha_vs_nmv_t": alpha_t,
        "verdict_single": v1, "verdict_deflated": v_all,
    }  # fmt: skip


def run_construction_trials(
    store: Store,
    universe: str,
    tickers: Sequence[str],
    m: Market,
    excess: dict[str, np.ndarray],
    mkt: np.ndarray,
    end: datetime,
) -> list[dict[str, Any]]:
    """Experiment 3: record every construction variant in ``trials.Ledger`` and deflate.

    Args:
        store: Scratch store holding the trial ledger.
        universe: Universe slug.
        tickers: Universe tickers.
        m: Market.
        excess: Daily excess returns.
        mkt: Daily market excess returns.
        end: Evaluation timestamp.

    Returns:
        List of trial result rows (single-trial and multi-trial deflated verdicts).
    """
    ledger, family, runs, gross_runs, starts = _record_family(
        store, universe, tickers, m, excess, mkt, end
    )
    times_s, matrix = ledger.matrix(family)
    sharpes = ledger.sharpes(family)
    variance = statistics.pvariance(sharpes) if len(sharpes) > 1 else 0.0
    cash_full = simulate(m, benchmarks.hold_cash(), FREE, CAPITAL)
    cash_by_t = dict(zip(cash_full.times, cash_full.returns, strict=True))
    bills_s = [cash_by_t[t] for t in times_s]
    nmv_row = matrix[[s.name for s in TRIAL_SPECS].index("nmv-plain")]
    s_yrs = (
        datetime.fromisoformat(times_s[-1]) - datetime.fromisoformat(times_s[0])
    ).days / YEAR_DAYS
    c_shared = replace(cash_full, times=tuple(times_s), returns=tuple(bills_s))
    # Evaluate each trial both standalone and deflated across the 10-trial ledger family.
    return [
        _trial_row(
            spec,
            universe,
            runs[spec.name],
            gross_runs[spec.name],
            cash_full,
            starts[spec.name],
            (tuple(times_s), matrix, bills_s, c_shared, nmv_row, len(times_s) / s_yrs, variance, i),
            end,
        )
        for i, spec in enumerate(TRIAL_SPECS)
    ]


def run_regimes(
    universe: str,
    run: Run,
    mkt: np.ndarray,
    start: int,
    vix_pairs: list[tuple[date, float]],
) -> list[dict[str, Any]]:
    """Experiment 4: funding-stress VIX terciles and fixed crisis windows.

    Args:
        universe: Universe slug.
        run: Trimmed baseline net BAB run.
        mkt: Universe daily market excess returns.
        start: Active start index in ``mkt``.
        vix_pairs: Sorted ``(date, VIXCLS)`` pairs.

    Returns:
        Regime and crisis-window result rows.
    """
    bills = run.bills or (0.0,) * len(run.returns)
    vix = bm.lookup_series([datetime.fromisoformat(t).date() for t in run.times], vix_pairs)
    mkt_a = mkt[start:]
    ok = np.isfinite(vix) & np.isfinite(mkt_a)
    q1, q2 = float(np.quantile(vix[ok], 1 / 3)), float(np.quantile(vix[ok], 2 / 3))
    out: list[dict[str, Any]] = []
    # Measure excess return and market beta in lagged low/mid/high VIX terciles.
    for label, lo, hi in (
        ("low_vix", -math.inf, q1),
        ("mid_vix", q1, q2),
        ("high_vix", q2, math.inf),
    ):
        idx = [
            i for i in range(1, len(run.returns)) if ok[i] and ok[i - 1] and lo < vix[i - 1] <= hi
        ]
        ex = [run.returns[i] - bills[i] for i in idx]
        xm = [float(mkt_a[i]) for i in idx]
        b_est = betas.beta(ex, xm, 5) if len(ex) > 10 else None
        sd = statistics.pstdev(ex) if len(ex) > 1 else 0.0
        out.append(
            {
                "experiment": "regime_vix",
                "universe": universe,
                "regime": label,
                "vix_cutoffs": [round(q1, 2), round(q2, 2)],
                "days": len(ex),
                "excess_ann": statistics.fmean(ex) * 252 if ex else 0.0,
                "sharpe": statistics.fmean(ex) / sd * math.sqrt(252) if sd > 0 else 0.0,
                "beta_mkt": b_est.value if b_est else 0.0,
                "beta_mkt_se": b_est.se if b_est else 0.0,
            }
        )
    return out + _crisis_windows(universe, run)


def _crisis_windows(universe: str, run: Run) -> list[dict[str, Any]]:
    """Cumulative return and drawdown during fixed stress windows (#219).

    Args:
        universe: Universe slug.
        run: Trimmed net run.

    Returns:
        Crisis-window result rows.
    """
    out: list[dict[str, Any]] = []
    # Compute cumulative net return and peak-to-trough drawdown per window.
    for name, w0, w1 in WINDOWS:
        win = [r for t, r in zip(run.times, run.returns, strict=True) if w0 <= t[:10] <= w1]
        if len(win) < 5:
            continue
        eq, peak, mdd = 1.0, 1.0, 0.0
        for r in win:
            eq *= 1.0 + r
            peak = max(peak, eq)
            mdd = min(mdd, eq / peak - 1.0)
        out.append(
            {
                "experiment": "crisis_window",
                "universe": universe,
                "window": name,
                "start": w0,
                "end": w1,
                "days": len(win),
                "total_return": eq - 1.0,
                "max_drawdown": mdd,
            }
        )
    return out
