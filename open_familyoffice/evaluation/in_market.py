"""In-market figures and the pool-candidate verdict, computed in the judge phase (#1535, #4221).

A run that holds cash most of the time needs its return on the periods in which it held
something. :func:`in_market` gives that return, its Sharpe ratio and its PSR over the bills,
paired with the benchmark. :func:`pool_candidate` judges them for a shared pool (#1427).

The harness charges an exit at the start of the next period. When that period holds nothing,
its cost is in no in-market return. So :func:`with_exits` takes it off the last period of the
spell that it closes (#4221).

These figures read only the finished runs. So this module is one of ``source_keys.JUDGING``, and
a change to it rejudges the records with no new simulation.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from itertools import pairwise
from typing import TYPE_CHECKING

from open_familyoffice.evaluation.evaluation import Check, Estimate
from open_familyoffice.evaluation.exposure_benchmark import NULL_P
from open_familyoffice.evaluation.exposure_null import _validate_series
from open_familyoffice.evaluation.stats.metrics import long_run_variance, psr, sharpe, sharpe_ratio
from open_familyoffice.site.labels import FLAT

if TYPE_CHECKING:
    from open_familyoffice.evaluation.runs import Run

LAGS = 5  # maximum Newey-West lags for in-market mean standard errors
IN_PERIODS = "in-market periods"
IN_RETURN = "in-market return"
IN_BENCH_RETURN = "in-market benchmark return"
IN_EXCESS = "in-market excess over benchmark"
IN_SHARPE = "in-market sharpe"
IN_BENCH_SHARPE = "in-market benchmark sharpe"
IN_SHARPE_DIFF = "in-market sharpe diff"
IN_PSR = "in-market psr"
SECTION = "in_market"  # key for the in-market summary in a recorded backtest JSON
POOL_CHECK = "pool candidate"
POOL_NULL_ALPHA = 0.05  # maximum exposure-matched null p-value for a pool candidate (#1535)
POOL_PSR_LEVEL = 0.95  # minimum in-market PSR against 0 for a pool candidate (#1535)


def with_exits(returns: Sequence[float], exposures: Sequence[float],
               drags: Sequence[float]) -> list[float]:  # fmt: skip
    """The returns, with each exit's cost moved into the last period of its spell (#4221).

    Args:
        returns: Strategy period returns, net of costs.
        exposures: Strategy gross exposure in each period.
        drags: Per-period trading costs in return units (``Run.drags``), or empty for none.

    Returns:
        The returns. A period that holds nothing, after one that held something, gives its
        cost to that one. The cost is a share of the capital that the held period left, so it
        scales with ``1 + r``. A spell that is still open at the end pays no exit. The
        returns of the periods that hold nothing stay as they were.

    Examples:
        >>> with_exits([0.0, 0.0], [1.0, 0.0], [0.001, 0.002])
        [-0.002, 0.0]
    """
    out = list(returns)
    if not drags:
        return out
    # The three series share the run's periods, so strict is equivalent.
    periods = enumerate(zip(exposures, drags, strict=True))  # pragma: no mutate
    for (i, (held, _)), (_, (after, cost)) in pairwise(periods):
        if held > 0 and after <= 0:
            out[i] -= cost * (1 + out[i])
    return out


def _mean_se(values: Sequence[float]) -> Estimate:
    """Sample mean with Newey-West standard error when 2 or more observations exist.

    Args:
        values: Non-empty sequence of numeric observations.

    Returns:
        An :class:`Estimate` with mean and optional standard error.
    """
    mean = statistics.fmean(values)
    if len(values) < 2:
        return Estimate(mean)
    lags = min(LAGS, len(values) - 1)
    se = math.sqrt(max(long_run_variance(values, lags), 0.0) / len(values))
    return Estimate(mean, se)


def _paired_sharpe_diff(ours: Sequence[float], theirs: Sequence[float]) -> Estimate | None:
    """Paired Sharpe ratio difference with Memmel (2003) asymptotic standard error.

    Args:
        ours: Strategy excess returns on in-market periods.
        theirs: Benchmark excess returns on the same in-market periods.

    Returns:
        ``Estimate(sr_ours - sr_theirs, se)``, or None when either series has no spread.
    """
    sr1, sr2 = sharpe_ratio(ours), sharpe_ratio(theirs)
    if sr1 is None or sr2 is None:
        return None
    rho = statistics.correlation(ours, theirs)
    var = (2.0 * (1.0 - rho) + 0.5 * (sr1 * sr1 + sr2 * sr2 - 2.0 * sr1 * sr2 * rho * rho)) / len(
        ours
    )
    return Estimate(sr1 - sr2, math.sqrt(max(var, 0.0)))


def in_market(
    returns: Sequence[float],
    benchmark: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float] = (),
    drags: Sequence[float] = (),
) -> dict[str, Estimate]:
    """Return and Sharpe ratio over bills strictly on in-market periods (#1535).

    Compares the strategy with ``benchmark`` on the exact same in-market periods using
    paired differences and standard errors. Each spell pays for its own exit
    (:func:`with_exits`, #4221).

    Args:
        returns: Strategy period returns.
        benchmark: Benchmark period returns on the same times.
        exposures: Strategy gross exposure in each period.
        bills: Per-period bill returns, or empty for zero.
        drags: Per-period trading costs in return units (``Run.drags``), or empty when no
            period without exposure has a cost, as in a replay of bets or contracts.

    Returns:
        Metrics keyed by :data:`IN_PERIODS`, :data:`IN_RETURN`, :data:`IN_BENCH_RETURN`,
        :data:`IN_EXCESS`, and (when 2+ non-flat periods exist) :data:`IN_SHARPE`,
        :data:`IN_PSR`, :data:`IN_BENCH_SHARPE`, and :data:`IN_SHARPE_DIFF`. Empty when
        no period has positive exposure.
    """
    bill_arr = _validate_series(returns, benchmark, exposures, bills)
    active = [i for i, g in enumerate(exposures) if g > 0]
    if not active:
        return {}
    returns = with_exits(returns, exposures, drags)
    # Filter to periods where the strategy held a position and form paired excess returns.
    strat_ex = [returns[i] - bill_arr[i] for i in active]
    bench_ex = [benchmark[i] - bill_arr[i] for i in active]
    diff = [returns[i] - benchmark[i] for i in active]
    out: dict[str, Estimate] = {
        IN_PERIODS: Estimate(float(len(active))),
        IN_RETURN: _mean_se(strat_ex),
        IN_BENCH_RETURN: _mean_se(bench_ex),
        IN_EXCESS: _mean_se(diff),
    }
    strat_spread = len(strat_ex) >= 2 and max(strat_ex) - min(strat_ex) > FLAT
    bench_spread = len(bench_ex) >= 2 and max(bench_ex) - min(bench_ex) > FLAT
    if strat_spread:
        out[IN_SHARPE] = sharpe(strat_ex)
        out[IN_PSR] = Estimate(psr(strat_ex))
    if bench_spread:
        out[IN_BENCH_SHARPE] = sharpe(bench_ex)
        if strat_spread and (paired := _paired_sharpe_diff(strat_ex, bench_ex)) is not None:
            out[IN_SHARPE_DIFF] = paired
    return out


def pool_candidate(oracle_caught: bool, metrics: Mapping[str, Estimate]) -> Check:
    """Separate pool-candidate verdict for shared-pool use (#1535, option a).

    Leaves the standalone verdict and ``verdict.MIN_EXPOSURE`` unchanged. Passes when the
    look-ahead oracle was caught and the exposure-matched null p-value is at most
    :data:`POOL_NULL_ALPHA`. Also requires positive in-market excess over bills and
    in-market PSR of at least :data:`POOL_PSR_LEVEL`.

    Args:
        oracle_caught: Whether the harness caught its planted look-ahead oracle.
        metrics: Evaluation metrics containing the in-market and null estimates.

    Returns:
        A :class:`Check` named :data:`POOL_CHECK`.
    """
    if not oracle_caught:
        return Check(POOL_CHECK, False, "planted look-ahead oracle was not caught")
    in_market_keys = (IN_PERIODS, IN_RETURN, IN_PSR)
    missing_in_market = [k for k in in_market_keys if k not in metrics]
    if missing_in_market:
        missing = [*missing_in_market, *([NULL_P] if NULL_P not in metrics else [])]
        detail = ", ".join(missing)
        return Check(POOL_CHECK, False, f"not enough in-market data to judge (missing {detail})")
    if NULL_P not in metrics:
        return Check(POOL_CHECK, False, "exposure-matched null does not apply")
    # Judge timing against the exposure-matched null and edge over bills on in-market periods.
    n = int(metrics[IN_PERIODS].value)
    ret, in_psr, pval = metrics[IN_RETURN].value, metrics[IN_PSR].value, metrics[NULL_P].value
    passed = pval <= POOL_NULL_ALPHA and ret > 0 and in_psr >= POOL_PSR_LEVEL
    status = "qualifies for the shared pool" if passed else "does not qualify for the shared pool"
    reason = (
        f"{status} ({n:,} in-market periods, null p={pval:.3f} vs {POOL_NULL_ALPHA:.2f}, "
        f"in-market return {ret:+.3%}, in-market PSR {in_psr:.3f} vs {POOL_PSR_LEVEL:.2f})"
    )
    return Check(POOL_CHECK, passed, reason)


def report(run: Run, benchmark: Run) -> dict[str, Estimate]:
    """The in-market figures of a finished run, paired with its primary benchmark (#4221).

    Args:
        run: The strategy's or the portfolio's run.
        benchmark: Its primary benchmark's run, on the same times.

    Returns:
        :func:`in_market`'s figures. Empty when the run never held a position.
    """
    exposures = [sum(abs(w) for w in h.values()) for h in run.held]
    return in_market(run.returns, benchmark.returns, exposures, run.bills, run.drags)
