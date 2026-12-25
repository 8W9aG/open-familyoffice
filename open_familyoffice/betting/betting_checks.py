"""Proper scoring, CLV, and benchmark reports for sports-betting evaluations (#742).

Separates reporting from the replay loop in :mod:`open_familyoffice.betting.betting`, mirroring
:mod:`open_familyoffice.evaluation.harness_checks`. Reports log and Brier losses against Shin
closing odds (:mod:`scoring`, :mod:`odds`), CLV (RQ6 #33), and random/favourite nulls.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Sequence
from typing import TYPE_CHECKING

from open_familyoffice.autocorrelation import lag1
from open_familyoffice.costs import cash
from open_familyoffice.evaluation.evaluation import Check, Estimate
from open_familyoffice.evaluation.exposure_benchmark import (
    NULL_P,
    NULL_PCT,
    REPS,
    _null_stats,
    capital_efficiency_metric,
)
from open_familyoffice.evaluation.harness_checks import averages
from open_familyoffice.evaluation.in_market import in_market, pool_candidate
from open_familyoffice.evaluation.stats import scoring, stress, tails
from open_familyoffice.evaluation.stats.metrics import (
    long_run_variance,
    min_track_record,
    moments,
    sharpe_ratio,
)
from open_familyoffice.graph.econometrics import serial

if TYPE_CHECKING:
    from open_familyoffice.betting.betting import Replay


def mean_estimate(values: Sequence[float]) -> Estimate:
    """Sample mean with Newey–West standard error when two or more values exist.

    Args:
        values: Non-empty sequence of numeric observations.

    Returns:
        An :class:`Estimate` with mean and optional standard error.
    """
    mean = statistics.fmean(values)
    if len(values) < 2:
        return Estimate(mean)
    lags = min(scoring.default_lags(len(values)), len(values) - 1)
    se = math.sqrt(max(long_run_variance(values, lags), 0.0) / len(values))
    return Estimate(mean, se)


def _compare_pair(scores: Sequence[float], reference: Sequence[float]) -> scoring.Difference | None:
    """Run :func:`scoring.compare` when 2+ events have non-constant loss differences.

    Args:
        scores: Model losses per event.
        reference: Closing-odds losses on the same events.

    Returns:
        The Diebold–Mariano :class:`scoring.Difference`, or None if untestable.
    """
    if len(scores) < 2 or len({a - b for a, b in zip(scores, reference, strict=True)}) < 2:
        return None
    return scoring.compare(scores, reference)


def _proper_scores(rep: Replay) -> tuple[dict[str, Estimate], list[Check]]:
    """Log score and Brier score against Shin de-margined closing odds.

    Args:
        rep: Completed betting replay.

    Returns:
        Metrics dict and non-gating Diebold–Mariano checks.
    """
    metrics: dict[str, Estimate] = {}
    checks: list[Check] = []
    if not rep.model_log:
        return metrics, checks
    ml, cl = statistics.fmean(rep.model_log), statistics.fmean(rep.closing_log)
    mb, cb = statistics.fmean(rep.model_brier), statistics.fmean(rep.closing_brier)
    metrics["log score"] = Estimate(ml)
    metrics["closing log score"] = Estimate(cl)
    metrics["brier score"] = Estimate(mb)
    metrics["closing brier score"] = Estimate(cb)
    # Diebold–Mariano test of loss difference (model − closing); negative means model wins.
    if (dl := _compare_pair(rep.model_log, rep.closing_log)) is not None:
        metrics["log score diff"] = Estimate(dl.mean, dl.se)
        checks.append(
            Check(
                "log score vs closing",
                dl.mean < 0,
                f"model {ml:.4f} vs closing {cl:.4f} (diff {dl.mean:+.4f}, "
                f"DM z={dl.statistic:+.2f}, p={dl.p_value:.3f}, n={dl.n})",
            )
        )
    if (db := _compare_pair(rep.model_brier, rep.closing_brier)) is not None:
        metrics["brier score diff"] = Estimate(db.mean, db.se)
        checks.append(
            Check(
                "brier score vs closing",
                db.mean < 0,
                f"model {mb:.4f} vs closing {cb:.4f} (diff {db.mean:+.4f}, "
                f"DM z={db.statistic:+.2f}, p={db.p_value:.3f}, n={db.n})",
            )
        )
    return metrics, checks


def betting_null(
    bet_odds: Sequence[float],
    bet_stakes: Sequence[float],
    unit_pnls: Sequence[float],
    pool_outcomes: Sequence[tuple[float, float]],
    *,
    reps: int = REPS,
    seed: int = 0,
) -> tuple[float, float, float, float] | None:
    """Price-matched, bet-count-matched random-bet null distribution (#1535).

    Draws ``reps`` random portfolios of the same bet count and stake sizes from match
    outcomes in the strategy's pre-match odds range. Widens the range by 10% when too few
    exact matches exist. Falls back to the full pool when fewer than ``len(bet_odds)`` remain.

    Args:
        bet_odds: Pre-match decimal odds of each bet placed.
        bet_stakes: Stake in units of each bet placed.
        unit_pnls: Realised profit or loss in units of each bet placed.
        pool_outcomes: Available ``(odds, unit_pnl)`` pairs across completed matches.
        reps: Number of random draws, at least 1.
        seed: Random seed for reproducibility.

    Returns:
        ``(mean_null_roi, null_se, percentile, p_value)``, or None with no bets or no pool.

    Raises:
        ValueError: ``reps`` is under 1.
    """
    if reps < 1:
        raise ValueError(f"reps must be at least 1: {reps}")
    if not bet_odds or not pool_outcomes:
        return None
    total_stake = math.fsum(bet_stakes)
    if total_stake <= 0:
        return None
    k = len(bet_odds)
    obs_roi = math.fsum(unit_pnls) / total_stake
    lo, hi = min(bet_odds), max(bet_odds)
    # Match the strategy's odds range first; widen only when too few candidates fall inside.
    matched = [pnl for price, pnl in pool_outcomes if lo - 1e-9 <= price <= hi + 1e-9]
    if len(matched) < max(k, 10):
        matched = [pnl for price, pnl in pool_outcomes if lo * 0.9 <= price <= hi * 1.1]
    if len(matched) < k:
        matched = [pnl for _, pnl in pool_outcomes]
    rng = random.Random(seed)
    nulls: list[float] = []
    for _ in range(reps):
        drawn = rng.sample(matched, k) if len(matched) >= k else rng.choices(matched, k=k)
        # bet_stakes and drawn both have length k, so strict is equivalent.
        pairs = zip(bet_stakes, drawn, strict=True)  # pragma: no mutate
        nulls.append(math.fsum(s * pnl for s, pnl in pairs) / total_stake)
    pct, pval = _null_stats(obs_roi, nulls)
    se = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
    return statistics.fmean(nulls), se, pct, pval


def score_reports(rep: Replay, seed: int = 0) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Build proper-scoring, CLV, and betting-benchmark metrics and non-gating checks.

    Args:
        rep: Completed betting replay.
        seed: Random seed for the price-matched random-bet null (#1535).

    Returns:
        ``(metrics, checks)`` added beside the verdict from :func:`verdict.judge`.
    """
    metrics: dict[str, Estimate] = {"bets": Estimate(float(rep.bets))}
    checks: list[Check] = []
    # Report ROI per unit staked separately from bankroll returns so stake sizing stays transparent.
    if rep.units_staked > 0:
        roi = math.fsum(rep.unit_pnls) / rep.units_staked
        metrics["roi"] = Estimate(roi, mean_estimate(rep.unit_pnls).se)
    sm, sc = _proper_scores(rep)
    metrics |= sm
    checks.extend(sc)
    if rep.clvs:
        clv_est = mean_estimate(rep.clvs)
        beat = sum(v > 0 for v in rep.clvs) / len(rep.clvs)
        metrics["clv"] = clv_est
        metrics["clv beat rate"] = Estimate(beat)
        checks.append(
            Check(
                "closing line value",
                clv_est.value > 0,
                f"mean CLV {clv_est.value:+.2%} across {len(rep.clvs)} bets "
                f"({beat:.1%} beat closing line)",
            )
        )
    _benchmark_reports(rep, metrics, checks, seed)
    return metrics, tuple(checks)


def _benchmark_reports(
    rep: Replay, metrics: dict[str, Estimate], checks: list[Check], seed: int
) -> None:
    """Populate random-bet null, margin, favourite ROI, and the betting benchmark check.

    Args:
        rep: Completed betting replay.
        metrics: Mutable metrics mapping updated in place.
        checks: Mutable checks list updated in place.
        seed: Random seed for :func:`betting_null`.
    """
    roi_val = metrics["roi"].value if "roi" in metrics else 0.0
    if rep.random_rois:
        metrics["mean margin"] = Estimate(statistics.fmean(rep.margins))
        metrics["favourite roi"] = Estimate(statistics.fmean(rep.favourite_rois))
    null = betting_null(rep.bet_odds, rep.bet_stakes, rep.unit_pnls, rep.pool_outcomes, seed=seed)
    if null is not None:
        # Record the price-matched, bet-count-matched random null and its permutation p-value.
        null_mean, null_se, pct, pval = null
        metrics["random null roi"] = Estimate(null_mean, null_se)
        metrics[NULL_PCT], metrics[NULL_P] = Estimate(pct), Estimate(pval)
        lo, hi = min(rep.bet_odds), max(rep.bet_odds)
        tail = (
            f", mean margin {metrics['mean margin'].value:.2%}) "
            f"and favourite {metrics['favourite roi'].value:+.2%}"
            if rep.random_rois
            else ")"
        )
        checks.append(
            Check(
                "betting benchmarks",
                roi_val > null_mean,
                f"strategy ROI {roi_val:+.2%} vs price-matched random-bet null {null_mean:+.2%} "
                f"(p={pval:.3f}, {rep.bets} bets in odds [{lo:.2f}, {hi:.2f}]{tail}",
            )
        )
        return
    if rep.random_rois:
        rand = statistics.fmean(rep.random_rois)
        metrics["random null roi"] = Estimate(rand)
        checks.append(
            Check(
                "betting benchmarks",
                roi_val > rand,
                f"strategy ROI {roi_val:+.2%} vs random-bet null {rand:+.2%} "
                f"(mean margin {metrics['mean margin'].value:.2%}) "
                f"and favourite {metrics['favourite roi'].value:+.2%}",
            )
        )


def extra_reports(
    rep: Replay, capital: float, mean_exp: float, seed: int = 0
) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Collect betting, cash, margin, proper-scoring, in-market, stress, and tail reports.

    Args:
        rep: Completed betting replay.
        capital: Starting bankroll in currency.
        mean_exp: Mean daily gross exposure.
        seed: Random seed for the price-matched random-bet null (#1535).

    Returns:
        ``(metrics, checks)`` merged into the :class:`Evaluation`.
    """
    score_m, score_c = score_reports(rep, seed=seed)
    bench = rep.bills if rep.bills else (0.0,) * len(rep.returns)
    # In-market figures and capital efficiency put low-exposure betting rules on a fair footing.
    extra: dict[str, Estimate] = {
        "costs": Estimate(rep.costs / capital),
        "mean gross exposure": Estimate(mean_exp),
        "time in market": Estimate(sum(e > 0 for e in rep.exposures) / len(rep.exposures)),
        "sharpe, excess": cash.excess_sharpe(rep.returns, rep.bills),
        **serial(cash.excess(rep.returns, rep.bills)),
        **averages(rep.returns),
        **capital_efficiency_metric(rep.returns, rep.exposures, rep.bills, rep.times),
        **in_market(rep.returns, bench, rep.exposures, rep.bills),
        **score_m,
    }
    # MinTRL is defined only for positive Sharpe ratios.
    sr = sharpe_ratio(rep.returns)
    if sr is not None and sr > 0:
        found = min_track_record(sr, *moments(rep.returns), rho=lag1(rep.returns))
        extra["min track record"] = Estimate(found)
    tail_m, tail_c = tails.report(rep.returns)
    margin_check = Check(
        "betting margin",
        True,
        f"Shin bookmaker margin paid is {rep.costs / capital:.2%} of starting capital across "
        f"{rep.bets} bets",
    )
    pool_c = pool_candidate(rep.oracle_caught, extra)
    checks = (
        pool_c,
        cash.check(rep.bills, rep.bill_gaps),
        margin_check,
        *score_c,
        stress.coverage(rep.times),
        *tail_c,
    )
    return {**extra, **tail_m}, checks
