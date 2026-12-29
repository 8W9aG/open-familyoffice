"""A pool member's size from its own past volatility (#3668)."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice.pooling.past_sizes import Sums, sizes
from open_familyoffice.pooling.pool_run import applied
from open_familyoffice.pooling.pool_spec import BAND, PoolSpec
from open_familyoffice.pooling.sleeve_pool import spans, weighed

FIRST = datetime(2026, 1, 1, tzinfo=UTC)
RISK = 0.1


def _ends(n, hours=24):
    return [(FIRST + timedelta(hours=hours * k)).isoformat() for k in range(n)]


def _volatility(returns, days):
    """The volatility a year of the daily returns so far, from its definition."""
    mean = sum(returns) / len(returns)
    var = sum((x - mean) ** 2 for x in returns) / len(returns)
    return math.sqrt(var * len(returns) / (days / 365.25))


def _noise(n, seed=0):
    rng = random.Random(seed)
    return [rng.gauss(0.001, 0.01) for _ in range(n)]


def test_a_size_is_the_risk_over_the_volatility_of_the_days_before_the_start():
    x = _noise(40)
    found = sizes(RISK, 10, _ends(40), [1.0] * 40, x)
    # Period 11 starts on day 10, which is 10 days after the first. It reads days 0 to 9.
    assert found[:11] == [0.0] * 11
    assert found[11] == pytest.approx(RISK / _volatility(x[:10], 10))
    held = found[11]
    for k in range(12, 40):  # a new size takes effect only outside the band
        new = RISK / _volatility(x[: k - 1], k - 1)
        held = new if abs(new - held) > BAND * held else held
        assert found[k] == pytest.approx(held)
    assert 2 < len(set(found[11:])) < 29


def test_a_later_return_never_changes_a_size():
    x = _noise(40)
    before = sizes(RISK, 5, _ends(40), [1.0] * 40, x)
    for k in range(40):
        shocked = [*x[:k], *(9.0 for _ in x[k:])]
        after = sizes(RISK, 5, _ends(40), [1.0] * 40, shocked)
        # Period k + 1 starts as period k ends, on the same day. So the shock moves k + 2.
        assert after[: k + 2] == before[: k + 2]
        if 5 <= k < 38:
            assert after[k + 2] != before[k + 2]


def test_the_window_and_the_warm_up_start_at_the_first_position():
    x = _noise(30)
    flat = [9.0, -9.0] * 5  # returns before the first position count for nothing
    found = sizes(RISK, 8, _ends(40), [0.0] * 10 + [0.5] * 30, flat + x)
    assert found[:10] == [0.0] * 10
    assert found[10:] == pytest.approx(sizes(RISK, 8, _ends(30), [1.0] * 30, x))
    assert sizes(RISK, 1, _ends(9), [0.0] * 9, x[:9]) == [0.0] * 9


def test_a_day_out_of_the_market_still_counts_and_a_gap_lengthens_the_span():
    x = [0.01, 0.0, 0.0, -0.02, 0.01, 0.0]
    found = sizes(RISK, 4, _ends(6), [1.0, 0.0, 0.0, 1.0, 1.0, 1.0], x)
    assert found[5] == pytest.approx(RISK / _volatility(x[:4], 4))
    ends = [_ends(60)[k] for k in (0, 1, 2, 50, 51)]
    found = sizes(RISK, 4, ends, [1.0] * 5, x[:5])
    assert found[4] == pytest.approx(RISK / _volatility(x[:3], 50))


def test_an_hourly_member_has_one_size_a_day_from_its_daily_returns():
    hourly = _noise(24 * 20, seed=3)
    found = sizes(RISK, 5, _ends(24 * 20, hours=1), [1.0] * 480, hourly)
    daily = [sum(hourly[24 * d : 24 * (d + 1)]) for d in range(20)]
    # The first period of a day starts in the day before. The rest start on the day itself.
    assert found[24 * 5] == 0.0
    assert found[24 * 5 + 1 : 24 * 6 + 1] == pytest.approx([RISK / _volatility(daily[:5], 5)] * 24)


def test_a_member_whose_returns_have_no_spread_has_no_size():
    found = sizes(RISK, 2, _ends(8), [1.0] * 8, [0.0] * 5 + [0.01, 0.0, 0.0])
    assert found[:7] == [0.0] * 7 and found[7] > 0


def _summed(days, span):
    """The volatility a year of the overlapping sums over ``span`` days, from its definition."""
    windows = [sum(days[k : k + span]) for k in range(len(days) - span + 1)]
    return math.sqrt(np.var(windows) / (1 - span / len(days)) * 365.25 / span)


def test_with_risk_days_a_size_reads_the_overlapping_sums_of_the_days_before():
    x = _noise(40)
    found = sizes(RISK, 10, _ends(40), [1.0] * 40, x, 4)
    assert found[:11] == [0.0] * 11
    held = RISK / _summed(x[:10], 4)
    assert found[11] == pytest.approx(held)
    for k in range(12, 40):
        new = RISK / _summed(x[: k - 1], 4)
        held = new if abs(new - held) > BAND * held else held
        assert found[k] == pytest.approx(held)
    assert found != sizes(RISK, 10, _ends(40), [1.0] * 40, x)


def test_with_risk_days_a_later_return_never_changes_a_size():
    x = _noise(40)
    before = sizes(RISK, 6, _ends(40), [1.0] * 40, x, 3)
    for k in range(6, 38):
        after = sizes(RISK, 6, _ends(40), [1.0] * 40, [*x[:k], *(9.0 for _ in x[k:])], 3)
        assert after[: k + 2] == before[: k + 2] and after[k + 2] != before[k + 2]


def test_with_risk_days_a_day_with_no_period_counts_as_zero():
    x = [0.01, -0.02, 0.015, 0.0, 0.0]
    ends = [_ends(60)[k] for k in (0, 3, 4, 20, 21)]
    days = [0.0] * 20
    days[0], days[3], days[4] = x[:3]
    found = sizes(RISK, 15, ends, [1.0] * 5, x, 5)
    assert found[:4] == [0.0] * 4
    assert found[4] == pytest.approx(RISK / _summed(days, 5))


def test_a_lagged_price_has_a_smaller_size_with_risk_days():
    true = _noise(800, seed=4)
    lagged = [sum(true[max(0, k - 4) : k + 1]) / 5 for k in range(800)]
    ends, held = _ends(800), [1.0] * 800
    daily, monthly = (sizes(RISK, 365, ends, held, lagged, d)[-1] for d in (None, 30))
    assert monthly < 0.6 * daily
    assert monthly == pytest.approx(sizes(RISK, 365, ends, held, true, 30)[-1], rel=0.1)


def test_a_record_of_one_window_has_no_variance():
    sums = Sums(3)
    for k, x in enumerate((0.01, -0.01, 0.02)):
        assert sums.variance() == 0.0, k
        sums.add(x)
    assert sums.variance() == 0.0
    sums.add(0.0)
    assert sums.variance() == pytest.approx(_summed([0.01, -0.01, 0.02, 0.0], 3) ** 2)


def test_the_sums_keep_the_path_and_the_windows_that_end_on_each_day():
    sums = Sums(2)
    for x in (0.01, -0.03, 0.05):
        sums.add(x)
    assert sums.path == pytest.approx([0.0, 0.01, -0.02, 0.03])
    assert sums.total == pytest.approx(-0.02 + 0.02)
    sums.add(0.04)  # the window of 0.05 and 0.04
    assert sums.total == pytest.approx(0.09)
    assert sums.square == pytest.approx(0.02**2 + 0.02**2 + 0.09**2)


def _pool(x, charge=None, cap=None):
    run = SimpleNamespace(times=tuple(_ends(len(x))), exposures=(0.5,) * len(x))
    spec = PoolSpec(9.0, risks={"a": RISK}, warm_up=5)
    return weighed({"a": run}, {"a": x}, run.times, [0.0] * len(x), cap, charge, spec)


def test_the_pool_holds_a_member_at_its_past_size():
    x = _noise(30, seed=1)
    want = sizes(RISK, 5, _ends(30), [0.5] * 30, x)
    returns, used, path, _ = _pool(x)
    assert max(want) * 0.5 < 9  # the budget cuts no request
    assert path["a"] == pytest.approx(want)
    assert returns == pytest.approx([s * r for s, r in zip(want, x, strict=True)])
    assert used == pytest.approx([0.5 * s for s in want])


def test_the_pool_passes_its_risk_days_to_the_sizes():
    x = _noise(30, seed=1)
    times = _ends(30)
    spec = PoolSpec(9.0, risks={"a": RISK}, warm_up=5, risk_days=3)
    covers = {"a": spans(times, times)}
    run = applied(spec, {"a": times}, covers, {"a": [1.0] * 30}, {"a": x}, None)
    assert run.exposures["a"] == pytest.approx(sizes(RISK, 5, times, [1.0] * 30, x, 3))
    assert run.exposures["a"] != pytest.approx(sizes(RISK, 5, times, [1.0] * 30, x))


def test_each_change_of_size_pays_for_the_money_that_it_moves():
    x = _noise(30, seed=1)
    calls = []

    def charge(sid, j, moved):
        calls.append((j, moved))
        return 0.001 * moved

    want = sizes(RISK, 5, _ends(30), [0.5] * 30, x)
    moves = [(j, abs(want[j] - want[j - 1])) for j in range(1, 30) if want[j] != want[j - 1]]
    free, paid = _pool(x)[0], _pool(x, charge)[0]
    assert calls == moves and moves[0] == (6, want[6]) and len(moves) > 2
    assert [a - b for a, b in zip(free, paid, strict=True)] == pytest.approx(
        [0.001 * dict(moves).get(j, 0.0) for j in range(30)])  # fmt: skip


def test_a_sleeve_on_a_sparse_calendar_is_sized_from_its_own_periods():
    times = _ends(60)
    own = times[10:50:2]
    x = _noise(20, seed=2)
    excess = [0.0] * 60
    for k in range(20):
        excess[10 + 2 * k] = x[k]
    spec = PoolSpec(risks={"a": RISK}, warm_up=5)
    covers = {"a": spans(own, times)}
    run = applied(spec, {"a": own}, covers, {"a": [1.0] * 20}, {"a": excess}, None)
    want = sizes(RISK, 5, own, [1.0] * 20, x)
    assert run.exposures["a"] == pytest.approx(want) and max(want) > 0
    assert run.factors["a"] == pytest.approx([0.0 if k is None else want[k] for k in covers["a"]])
    gated = replace(spec, gates={"a": "up"}, inside={"a": (False,) * 19 + (True,)})
    shut = applied(gated, {"a": own}, covers, {"a": [1.0] * 20}, {"a": excess}, None)
    assert shut.exposures["a"] == pytest.approx([0.0] * 19 + want[19:])
