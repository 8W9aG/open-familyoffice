"""The point-in-time check of a precomputed feature (#370)."""

import math
import statistics
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Market, Settings, evaluate
from open_familyoffice.store import pointintime as pit
from open_familyoffice.units import Source
from tests.test_harness import AT, _hold, _registry, _walk

START = datetime(2026, 1, 1, tzinfo=UTC)


def expanding_mean(values):
    """A feature that looks only back: the mean of the values so far."""
    return [statistics.fmean(values[: i + 1]) for i in range(len(values))]


def demeaned(values):
    """A feature that looks ahead: each value less the whole series' mean."""
    mean = statistics.fmean(values)
    return [v - mean for v in values]


def centred(values):
    """A centred moving average of three, NaN at both ends: it reads the next value."""
    inner = [statistics.fmean(values[i - 1 : i + 2]) for i in range(1, len(values) - 1)]
    return [math.nan, *inner, math.nan] if len(values) > 1 else [math.nan]


def warm(values):
    """A trailing change, NaN on the first value."""
    return [math.nan, *(b - a for a, b in zip(values, values[1:], strict=False))]


def market(values):
    times = [START + timedelta(days=i) for i in range(len(values))]
    return Market(times, {"AAA": dict(zip(times, values, strict=True))}, {}, {})


VALUES = [1.0, 3.0, 2.0, 5.0, 4.0, 6.0, 8.0, 7.0, 9.0, 10.0]


def test_a_feature_that_looks_back_keeps_its_past():
    for f in (expanding_mean, warm):
        assert all(pit.point_in_time(f, VALUES, c) is None for c in range(len(VALUES) - 1))


def test_a_feature_that_looks_ahead_changes_at_its_first_value():
    assert pit.point_in_time(demeaned, VALUES, 4) == 0
    assert pit.point_in_time(centred, VALUES, 4) == 4  # its last value read a value after it


def test_values_match_to_a_relative_tolerance():
    def noisy(values):
        return [v * (1 + 1e-12 * (len(values) % 2)) for v in values]

    def off(values):
        return [v * (1 + 1e-6 * (len(values) % 2)) for v in values]

    assert pit.point_in_time(noisy, VALUES, 2) is None  # recomputed in its last bits
    assert pit.point_in_time(off, VALUES, 2) == 0  # 3 values against 10: only one is scaled
    assert pit.REL_TOL == 1e-9


@pytest.mark.parametrize(("cut", "message"), [
    (-1, "cut -1 must be before the last index of 10 values"),
    (9, "cut 9 must be before the last index of 10 values"),
])  # fmt: skip
def test_a_cut_must_leave_later_values(cut, message):
    with pytest.raises(ValueError, match=f"^{message}$"):
        pit.point_in_time(expanding_mean, VALUES, cut)


@pytest.mark.parametrize("compute", [lambda v: v[:-1], lambda v: [*v, 0.0] if len(v) > 5 else v])
def test_a_feature_gives_one_value_per_value(compute):
    with pytest.raises(ValueError, match="^the feature must give one value per value$"):
        pit.point_in_time(compute, VALUES, 2)


def test_the_check_names_the_first_date_that_changed():
    bad = pit.check(pit.Feature("demeaned", "AAA", demeaned), market(VALUES))
    assert (bad.name, bad.passed) == ("point in time: demeaned", False)
    assert bad.reason == (
        "a warning that doesn't change the verdict (#370): demeaned changes at 2026-01-01 "
        "when later data are added, so it looks ahead"
    )
    late = pit.check(pit.Feature("centred", "AAA", centred), market(VALUES))
    assert "centred changes at 2026-01-03 when" in late.reason  # its first cut is at 2
    good = pit.check(pit.Feature("mean", "AAA", expanding_mean), market(VALUES))
    assert good.passed and good.reason.endswith("mean keeps its past at 4 cut(s)")
    assert pit.CUTS == 4


def test_the_cuts_are_spread_and_never_the_last_close():
    seen = []

    def spy(values):
        seen.append(len(values))
        return list(values)

    pit.check(pit.Feature("spy", "AAA", spy), market(VALUES), cuts=4)
    assert sorted(set(seen) - {10}) == [3, 5, 7, 9]  # cuts at 2, 4, 6 and 8
    seen.clear()
    pit.check(pit.Feature("spy", "AAA", spy), market([1.0, 2.0, 3.0]), cuts=4)
    assert sorted(set(seen) - {3}) == [1, 2]  # 3 * 4 // 5 is 2, the last close, so it is left out


def test_a_series_too_short_to_cut_passes_and_says_so():
    one = pit.check(pit.Feature("x", "AAA", demeaned), market([1.0]))
    assert one.passed
    assert one.reason.endswith("(#370): x has too few closes to cut")
    two = pit.check(pit.Feature("x", "AAA", demeaned), market([1.0, 2.0]))
    assert not two.passed  # one cut, at 0


def test_checks_keep_the_features_order():
    features = (pit.Feature("b", "AAA", demeaned), pit.Feature("a", "AAA", expanding_mean))
    assert [c.name for c in pit.checks(features, market(VALUES))] == [
        "point in time: b", "point in time: a"]  # fmt: skip
    assert pit.checks((), market(VALUES)) == ()


def test_the_harness_reports_a_feature_but_its_verdict_ignores_it():
    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(400, seed=4)}
    plain = evaluate(reg, records, s, _hold, AT, Settings(VENUES["ibkr-us-stocks"]))
    feature = pit.Feature("demeaned", "AAA", demeaned)
    flagged = evaluate(reg, records, s, _hold, AT,
                       Settings(VENUES["ibkr-us-stocks"], features=(feature,)))  # fmt: skip
    assert flagged.verdict == plain.verdict
    assert flagged.checks[:-1] == plain.checks
    last = flagged.checks[-1]
    assert (last.name, last.passed) == ("point in time: demeaned", False)
    assert Settings(VENUES["ibkr-us-stocks"]).features == ()
