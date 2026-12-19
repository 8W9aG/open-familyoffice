"""The test of the check "excess after costs and tax": a monthly Sharpe gap above zero (#3583).

From protocol version 14, the check passes only when the unit's Sharpe ratio over the bills
beats its benchmark's on monthly returns, and a one-sided test separates the gap from zero
at ``verdict.GAP_LEVEL``. The maintainer chose this on #3583 (option 4: a test on returns
compounded to a fixed frequency, monthly, at one-sided 10%).

- **Monthly returns.** :func:`monthly` compounds each calendar month's returns and bills.
  A stale price, such as a fund's daily price on hourly bars, makes the returns of short
  bars autocorrelated and makes their Sharpe ratio too high. A month removes most of that
  effect. It also puts records with different bar lengths on one scale.
- **Against a benchmark that varies:** Ledoit and Wolf's (2008) studentized circular block
  bootstrap of the difference of two Sharpe ratios (``sharpe_test.bootstrap_test``). That
  test is two-sided and symmetric, so the one-sided p-value is half its p-value when the gap
  is above zero, and 1 less that half when it is not.
- **Against cash:** the benchmark's excess over the bills is 0 each month, so its Sharpe
  ratio is 0. A Sharpe ratio is above 0 exactly when the mean excess is above 0. So
  :func:`_mean_test` tests the mean monthly excess against 0, with a studentized circular
  block bootstrap.
- **The block** is the larger of the two series' Politis–White blocks
  (``bootstrap.politis_white_block``). ``sharpe_test.calibrate_block`` is the paper's
  choice, but it costs about a million bootstrap samples for each unit.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import groupby

from open_familyoffice.bootstrap import circular, politis_white_block
from open_familyoffice.sharpe_test import MIN_PERIODS, bootstrap_test

REPS = 4999  # the bootstrap samples of each test, as in sharpe_test.bootstrap_test
MONTH = 7  # the characters of an ISO 8601 time that name its month: "YYYY-MM"


@dataclass(frozen=True)
class GapTest:
    """The monthly Sharpe gap of a unit over its benchmark, and its one-sided test.

    Attributes:
        gap: The unit's monthly Sharpe ratio over the bills, less the benchmark's.
        p_value: The one-sided p-value of the gap against 0. A small value means that the
            gap is above 0. It is 1 when the test can't run, as with too few months.
        months: The months that the test reads.
        block: The bootstrap's block length, in months. 0 when the test didn't run.
    """

    gap: float
    p_value: float
    months: int
    block: int


def monthly(times: Sequence[str], returns: Sequence[float], bills: Sequence[float]) -> list[float]:
    """Each calendar month's compounded excess over the bills: Π(1 + r) − Π(1 + b).

    A period belongs to the month of its end time, as the time is written. The first and the
    last months can be part months.

    Args:
        times: The end of each period, ISO 8601, in order.
        returns: Each period's return.
        bills: Each period's bill return, or empty when no bill rate is known.

    Returns:
        One excess return for each month, in order.

    Raises:
        ValueError: The three series differ in length.

    Examples:
        >>> times = ["2020-01-30", "2020-01-31", "2020-02-03"]
        >>> [round(x, 6) for x in monthly(times, [0.1, 0.1, -0.05], [0.0, 0.01, 0.0])]
        [0.2, -0.05]
    """
    rates = bills or [0.0] * len(returns)
    if not len(times) == len(returns) == len(rates):
        raise ValueError(f"{len(times)} times, {len(returns)} returns and {len(rates)} bills")
    rows = zip(times, returns, rates, strict=True)
    out = []
    for _, group in groupby(rows, key=lambda row: row[0][:MONTH]):
        grown = held = 1.0
        for _, r, b in group:
            grown *= 1 + r
            held *= 1 + b
        out.append(grown - held)
    return out


def _sharpe(values: Sequence[float]) -> float:
    """The Sharpe ratio of excess returns: the mean over the population SD, or 0 with none.

    Args:
        values: The excess returns.

    Returns:
        The ratio. A series that doesn't vary has the ratio 0, as in ``cash.excess_sharpe``.
    """
    spread = statistics.pstdev(values)
    return statistics.fmean(values) / spread if spread else 0.0


def _block_se(values: Sequence[float], block: int) -> float:
    """The standard error of the mean, from the means of non-overlapping blocks.

    With l = ⌊T/b⌋ blocks of b periods, the long-run variance is (b/l)·Σⱼ (m̄ⱼ − m̄)², where
    m̄ⱼ is block j's mean and m̄ the whole mean. The error is its root over √T.

    Args:
        values: The series, at least ``block`` long.
        block: The block length b.

    Returns:
        The standard error, never negative.
    """
    n, count = len(values), len(values) // block
    mean = statistics.fmean(values)
    blocks = (values[j * block : (j + 1) * block] for j in range(count))
    lrv = block * statistics.fmean((statistics.fmean(b) - mean) ** 2 for b in blocks)
    return math.sqrt(lrv / n)


def _mean_test(values: Sequence[float], block: int, reps: int, seed: int) -> float:
    """The one-sided p-value of a mean above 0, by a studentized circular block bootstrap.

    The statistic is t = m̄/se, with :func:`_block_se`. Each sample gives
    t* = (m̄* − m̄)/se*. The p-value is (1 + #{t* ≥ t})/(reps + 1).

    Args:
        values: The monthly excess returns.
        block: The block length, from 1 to T.
        reps: The bootstrap samples.
        seed: The random seed.

    Returns:
        The p-value.
    """
    mean = statistics.fmean(values)
    se = _block_se(values, block)
    if se == 0:  # every block has the same mean: no error to divide by, so no test
        return 1.0
    t = mean / se
    rng = random.Random(seed)
    n = len(values)
    above = 0
    for _ in range(reps):
        sample = [values[i] for i in circular(n, block, rng)]
        spread = _block_se(sample, block)
        # A sample with no spread gives no statistic: it counts against, as in sharpe_test.
        if spread == 0 or (statistics.fmean(sample) - mean) / spread >= t:
            above += 1
    return (1 + above) / (reps + 1)


def against(times: Sequence[str], ours: Sequence[float], theirs: Sequence[float],
         bills: Sequence[float], seed: int, *, reps: int = REPS) -> GapTest:  # fmt: skip
    """The monthly Sharpe gap of ``ours`` over ``theirs``, and its one-sided p-value.

    Args:
        times: The end of each period, ISO 8601, in order.
        ours: The unit's returns after costs and tax, one for each period.
        theirs: The benchmark's returns after costs and tax, on the same periods. For a
            ``cash`` benchmark, pass the bills (or zeros).
        bills: Each period's bill return, or empty when no bill rate is known.
        seed: The bootstrap's random seed.
        reps: The bootstrap samples.

    Returns:
        The test. With fewer than ``sharpe_test.MIN_PERIODS`` months, when the unit's
        monthly excess doesn't vary, or when the gap's HAC error is 0, the p-value is 1 and
        the block 0.
    """
    a, b = monthly(times, ours, bills), monthly(times, theirs, bills)
    gap = _sharpe(a) - _sharpe(b)
    if len(a) < MIN_PERIODS or statistics.pvariance(a) == 0:
        return GapTest(gap, 1.0, len(a), 0)
    if statistics.pvariance(b) == 0:  # cash: test the mean excess against 0
        block = politis_white_block(a)
        return GapTest(gap, _mean_test(a, block, reps, seed), len(a), block)
    block = max(politis_white_block(a), politis_white_block(b))
    try:
        two = bootstrap_test(a, b, block, reps=reps, seed=seed).p_value
    except ZeroDivisionError:  # the gap's HAC error is 0, as for the benchmark itself: no test
        return GapTest(gap, 1.0, len(a), 0)
    return GapTest(gap, two / 2 if gap > 0 else 1 - two / 2, len(a), block)


def hardest(tests: Sequence[GapTest]) -> GapTest:
    """The test against the hardest benchmark: the largest p-value, then the smallest gap.

    A unit must beat every benchmark, so the check reads the test that it is least sure of.

    Args:
        tests: One test for each benchmark, at least one.

    Returns:
        That test.
    """
    return max(tests, key=lambda t: (t.p_value, -t.gap))
