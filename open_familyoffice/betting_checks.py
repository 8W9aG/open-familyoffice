"""Proper scoring, CLV, and benchmark reports for sports-betting evaluations (#742).

Separates reporting from the replay loop in :mod:`open_familyoffice.betting`, mirroring
:mod:`open_familyoffice.harness_checks`. Reports log and Brier losses against Shin
closing odds (:mod:`scoring`, :mod:`odds`), CLV (RQ6 #33), and random/favourite nulls.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from typing import TYPE_CHECKING

from open_familyoffice import cash, scoring, stress, tails
from open_familyoffice.evaluation import Check, Estimate
from open_familyoffice.harness_checks import averages
from open_familyoffice.metrics import long_run_variance, min_track_record, moments, sharpe_ratio

if TYPE_CHECKING:
    from open_familyoffice.betting import Replay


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


def score_reports(rep: Replay) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Build proper-scoring, CLV, and betting-benchmark metrics and non-gating checks.

    Args:
        rep: Completed betting replay.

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
    if rep.random_rois:
        rand = statistics.fmean(rep.random_rois)
        fav = statistics.fmean(rep.favourite_rois)
        margin = statistics.fmean(rep.margins)
        metrics["random null roi"] = Estimate(rand)
        metrics["mean margin"] = Estimate(margin)
        metrics["favourite roi"] = Estimate(fav)
        roi_val = metrics["roi"].value if "roi" in metrics else 0.0
        checks.append(
            Check(
                "betting benchmarks",
                roi_val > rand,
                f"strategy ROI {roi_val:+.2%} vs random-bet null {rand:+.2%} "
                f"(mean margin {margin:.2%}) and favourite {fav:+.2%}",
            )
        )
    return metrics, tuple(checks)


def extra_reports(
    rep: Replay, capital: float, mean_exp: float
) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Collect betting, cash, margin, proper-scoring, stress, and tail reports.

    Args:
        rep: Completed betting replay.
        capital: Starting bankroll in currency.
        mean_exp: Mean daily gross exposure.

    Returns:
        ``(metrics, checks)`` merged into the :class:`Evaluation`.
    """
    score_m, score_c = score_reports(rep)
    extra: dict[str, Estimate] = {
        "costs": Estimate(rep.costs / capital),
        "mean gross exposure": Estimate(mean_exp),
        "time in market": Estimate(sum(e > 0 for e in rep.exposures) / len(rep.exposures)),
        "sharpe, excess": cash.excess_sharpe(rep.returns, rep.bills),
        **averages(rep.returns),
        **score_m,
    }
    # MinTRL is defined only for positive Sharpe ratios.
    sr = sharpe_ratio(rep.returns)
    if sr is not None and sr > 0:
        extra["min track record"] = Estimate(min_track_record(sr, *moments(rep.returns)))
    tail_m, tail_c = tails.report(rep.returns)
    margin_check = Check(
        "betting margin",
        True,
        f"Shin bookmaker margin paid is {rep.costs / capital:.2%} of starting capital across "
        f"{rep.bets} bets",
    )
    checks = (
        cash.check(rep.bills, rep.bill_gaps),
        margin_check,
        *score_c,
        stress.coverage(rep.times),
        *tail_c,
    )
    return {**extra, **tail_m}, checks
