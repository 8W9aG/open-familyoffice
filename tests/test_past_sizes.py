"""A pool member's size from its own past volatility (#3668)."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from open_familyoffice.pooling.past_sizes import sizes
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
