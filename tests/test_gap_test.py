"""The monthly Sharpe gap test of the check "excess after costs and tax" (#3583)."""

# Reads data: open_familyoffice

import random
import statistics
from datetime import date, timedelta

import pytest

from open_familyoffice.bootstrap_blocks import gap_test as g
from open_familyoffice.evaluation.stats.sharpe_test import bootstrap_test


def _days(n, start=date(2020, 1, 1)):
    """``n`` daily ISO 8601 times from ``start``."""
    return [(start + timedelta(days=k)).isoformat() for k in range(n)]


def _pair(n, edge, seed=1):
    """A benchmark's daily returns, and a unit's: the benchmark's half plus ``edge`` a day."""
    rng = random.Random(seed)
    theirs = [rng.gauss(0.0003, 0.01) for _ in range(n)]
    ours = [0.5 * t + rng.gauss(edge, 0.004) for t in theirs]
    return ours, theirs


def test_monthly_compounds_each_calendar_month_over_the_bills():
    times = ["2020-01-30T21:00:00+00:00", "2020-01-31T21:00:00+00:00", "2020-02-03"]
    got = g.monthly(times, [0.1, 0.1, -0.05], [0.0, 0.01, 0.0])
    assert got == pytest.approx([1.1 * 1.1 - 1.01, -0.05])
    assert g.monthly(times, [0.1, 0.1, -0.05], []) == pytest.approx([0.21, -0.05])
    with pytest.raises(ValueError, match="3 times, 2 returns and 2 bills"):
        g.monthly(times, [0.1, 0.1], [0.0, 0.0])


def test_a_real_edge_passes_and_no_edge_does_not():
    times = _days(3 * 365)
    ours, theirs = _pair(len(times), 0.002)
    found = g.against(times, ours, theirs, [], seed=0, reps=499)
    assert found.months == 36 and found.gap > 0 and found.p_value < 0.05 and found.block >= 1
    a, b = g.monthly(times, ours, []), g.monthly(times, theirs, [])
    two = bootstrap_test(a, b, found.block, reps=499, seed=0).p_value
    assert found.p_value == two / 2  # half the symmetric two-sided p-value
    flat, theirs = _pair(len(times), 0.0, seed=5)
    loose = g.against(times, flat, theirs, [], seed=0, reps=499)
    assert loose.p_value > 0.10


def test_a_gap_below_zero_takes_one_less_half_the_p_value():
    times = _days(3 * 365)
    theirs, ours = _pair(len(times), 0.002)  # the benchmark has the edge
    found = g.against(times, ours, theirs, [], seed=0, reps=199)
    a, b = g.monthly(times, ours, []), g.monthly(times, theirs, [])
    two = bootstrap_test(a, b, found.block, reps=199, seed=0).p_value
    assert found.gap < 0 and found.p_value == 1 - two / 2 and found.p_value > 0.5


def test_against_cash_it_tests_the_mean_monthly_excess():
    times = _days(3 * 365)
    bills = [0.0001] * len(times)
    rng = random.Random(2)
    ours = [b + rng.gauss(0.001, 0.005) for b in bills]
    found = g.against(times, ours, bills, bills, seed=0, reps=499)
    a = g.monthly(times, ours, bills)
    assert found.gap == pytest.approx(statistics.fmean(a) / statistics.pstdev(a))
    assert found.p_value < 0.05 and found.block == g.politis_white_block(a)
    losing = [b - (o - b) for o, b in zip(ours, bills, strict=True)]
    assert g.against(times, losing, bills, bills, seed=0, reps=499).p_value > 0.9


def test_the_test_cannot_run_on_too_few_months_or_a_flat_or_identical_series():
    times = _days(150)  # five months
    ours, theirs = _pair(150, 0.01)
    short = g.against(times, ours, theirs, [], seed=0)
    assert short == g.GapTest(short.gap, 1.0, 5, 0) and short.gap > 0
    times = _days(365)
    bills = [0.0001] * 365
    assert g.against(times, bills, bills, bills, seed=0) == g.GapTest(0.0, 1.0, 12, 0)
    ours, _ = _pair(365, 0.001)
    same = g.against(times, ours, ours, [], seed=0)  # the benchmark itself: no HAC error
    assert same == g.GapTest(0.0, 1.0, 12, 0)


def test_the_mean_test_and_its_block_error():
    assert g._block_se([1.0, 3.0, 1.0, 3.0], 2) == 0.0  # each block's mean is 2
    assert g._mean_test([1.0, 3.0, 1.0, 3.0], 2, 99, 0) == 1.0
    # Blocks of 2: means 1 and 3 around 2, so the long-run variance is 2·1 and the error √(2/4).
    assert g._block_se([0.0, 2.0, 2.0, 4.0], 2) == pytest.approx((2 / 4) ** 0.5)
    rng = random.Random(4)
    up = [rng.gauss(0.5, 1.0) for _ in range(60)]
    assert g._mean_test(up, 2, 499, 0) < 0.01
    assert g._mean_test([-x for x in up], 2, 499, 0) > 0.99
    assert g._mean_test(up, 2, 99, 0) == g._mean_test(up, 2, 99, 0)  # seeded


def test_the_hardest_benchmark_has_the_largest_p_value_then_the_smallest_gap():
    easy, hard, tied = (
        g.GapTest(0.3, 0.01, 12, 2),
        g.GapTest(0.1, 0.2, 12, 2),
        g.GapTest(0.05, 0.2, 12, 2),
    )
    assert g.hardest([easy, hard]) == hard
    assert g.hardest([hard, tied, easy]) == tied


def test_every_case_that_the_package_builds_names_its_times():
    # #3583: a Case with no times tests each period as its own month. The betting harness
    # forgot them once, and 98 records tested a match day as a month. So each Case that the
    # package builds must pass times= or gap_test=.
    import ast
    from pathlib import Path

    repo = Path(__file__).parents[1]
    if repo.name == "mutants":
        repo = repo.parent
    root = repo / "open_familyoffice"
    missing = []
    for path in sorted(root.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "Case":
                names = {k.arg for k in node.keywords}
                if not names & {"times", "gap_test"}:
                    missing.append(f"{path.relative_to(root)}:{node.lineno}")
    assert not missing, f"a Case with no times: {missing}"
