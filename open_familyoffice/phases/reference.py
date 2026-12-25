"""The verdict of a passive strategy: a reference, not a trial that passed or failed (#3933).

A passive strategy buys and holds, so it has no thesis to reject and no trial to deflate. Its
record keeps the return, the risk and the excess over its benchmark. The DSR, PBO, StepM, the
excess check and the drawdown cap decide on an edge or a paper trade, so it has none of them.
It has no test of its timing either, because it is always invested.
"""

from __future__ import annotations

from dataclasses import replace

from open_familyoffice.evaluation.evaluation import REFERENCE, Check, Evaluation
from open_familyoffice.evaluation.exposure_benchmark import NULL_P, NULL_PCT
from open_familyoffice.evaluation.in_market import POOL_CHECK
from open_familyoffice.evaluation.verdict import Case, judge
from open_familyoffice.units import Strategy

CHECKS = ("look-ahead oracle", "position", "returns vary")  # the verdict's checks that it keeps
EDGE_METRICS = ("dsr", "pbo")  # the metrics that only a trial has
TIMING_METRICS = (NULL_PCT, NULL_P)  # random timing at the same exposure, which it can't beat
TIMING_CHECKS = (POOL_CHECK, "competitor")  # a passive GLD's competitor is GLD itself
REASON = (
    "a passive strategy claims no edge, so it is a reference to compare with. It is neither "
    "rejected nor counted as a trial (#3933)"
)


def judged(case: Case, strategy: Strategy) -> Evaluation:
    """The verdict on a strategy: ``verdict.judge``'s, or a reference for a passive one.

    Args:
        case: The strategy's case.
        strategy: The strategy.

    Returns:
        The evaluation record.
    """
    e = judge(case)
    if strategy.passive is None:
        return e
    checks = tuple(c for c in e.checks if c.name in CHECKS)
    metrics = {k: v for k, v in e.metrics.items() if k not in EDGE_METRICS}
    return replace(e, checks=(*checks, Check(REFERENCE, True, REASON)), metrics=metrics,
                   verdict=REFERENCE)  # fmt: skip


def untimed(e: Evaluation) -> Evaluation:
    """The record without the tests of timing, when it is a reference's.

    Args:
        e: The evaluation record, with the harness's own checks and metrics.

    Returns:
        The record. Any other verdict's record comes back as it is.
    """
    if e.verdict != REFERENCE:
        return e
    metrics = {k: v for k, v in e.metrics.items() if k not in TIMING_METRICS}
    return replace(e, checks=tuple(c for c in e.checks if c.name not in TIMING_CHECKS),
                   metrics=metrics)  # fmt: skip
