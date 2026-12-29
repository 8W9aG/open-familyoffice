"""The shared pool of capital for sleeves of every kind (#3482)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest

from open_familyoffice.betting import betting_portfolios
from open_familyoffice.costs import capital
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.pooling.sleeve_pool import BAND, grants, pooled, spans, weighed, within
from open_familyoffice.units import SHARED_POOL, Holding, Portfolio
from tests.test_betting_portfolios import NOW, _rep

T = ["t0", "t1", "t2", "t3", "t4"]  # the calendar: these sort as times do
NO_BILLS = [0.0] * len(T)


def _excess(own, values):
    """A sleeve's excess on the calendar: each value at the end of its own period."""
    at = dict(zip(own, values, strict=True))
    return [at.get(t, 0.0) for t in T]


# spans and grants


def test_spans_gives_each_time_the_sleeve_s_period_and_none_outside_its_dates():
    assert spans(["t1", "t3"], T) == [None, 0, 1, 1, None]
    assert spans(["t0", "t1", "t2", "t3", "t4"], T) == [0, 1, 2, 3, 4]
    assert spans([], T) == [None] * 5
    assert spans(["t4"], T) == [None, None, None, None, 0]


def test_grants_gives_each_request_when_they_fit_and_cuts_them_pro_rata_when_not():
    assert grants({"a": 0.5, "b": 0.5}, 1.0) == ({"a": 0.5, "b": 0.5}, False)
    given, cut = grants({"a": 0.75, "b": 0.25}, 0.5)
    assert given == pytest.approx({"a": 0.375, "b": 0.125}) and cut
    assert grants({}, 0.0) == ({}, False)


def test_grants_serves_the_first_sleeves_before_the_others():
    asks = {"a": 0.5, "b": 0.5, "c": 0.25}
    assert grants(asks, 2.0, ["b"]) == (asks, False)
    given, cut = grants(asks, 0.75, ["b"])  # a and c share the 0.25 that b leaves
    assert given == pytest.approx({"a": 1 / 6, "b": 0.5, "c": 1 / 12}) and cut
    given, cut = grants(asks, 0.5, ["a", "b"])  # the first ones share a shortage between them
    assert given == pytest.approx({"a": 0.25, "b": 0.25, "c": 0.0}) and cut
    # Alone, the first ones are cut too.
    assert grants({"a": 1.0}, 0.5, ["a"]) == ({"a": 0.5}, True)


# pooled


def test_one_sleeve_runs_at_its_own_size_and_adds_its_excess_to_the_bills():
    bills = [0.001] * 5
    p = pooled(T, {"a": T}, {"a": [0.5] * 5}, {"a": [0.01, -0.02, 0.0, 0.03, 0.01]}, bills)
    assert p.path["a"] == (1.0,) * 5
    assert p.returns == pytest.approx((0.011, -0.019, 0.001, 0.031, 0.011))
    assert p.exposures == (0.5,) * 5 and p.scaled == (False,) * 5
    assert p.demands["a"] == (0.5,) * 5


def test_two_sleeves_that_fit_each_take_their_request_and_two_that_dont_are_cut():
    owns = {"a": T, "b": T}
    fit = pooled(T, owns, {"a": [0.25] * 5, "b": [0.5] * 5}, {"a": [0.01] * 5, "b": [0.02] * 5},
                 NO_BILLS)  # fmt: skip
    assert fit.path == {"a": (1.0,) * 5, "b": (1.0,) * 5}
    assert fit.returns == pytest.approx((0.03,) * 5) and fit.exposures == (0.75,) * 5
    over = pooled(T, owns, {"a": [1.0] * 5, "b": [1.0] * 5}, {"a": [0.03] * 5, "b": [0.01] * 5},
                  NO_BILLS)  # fmt: skip
    # They ask for 2 in all, so each gets half its request.
    assert over.path == {"a": (0.5,) * 5, "b": (0.5,) * 5}
    assert over.exposures == pytest.approx((1.0,) * 5) and over.scaled == (True,) * 5
    assert over.returns == pytest.approx((0.02,) * 5)
    # With no cap, a request is at most the whole pool: 1 of a demand of 1.5.
    big = pooled(T, {"a": T}, {"a": [1.5] * 5}, {"a": [0.03] * 5}, NO_BILLS)
    assert big.path["a"] == pytest.approx((2 / 3,) * 5) and big.scaled == (False,) * 5


def test_a_running_sleeve_keeps_its_capital_and_a_new_request_gets_what_is_left():
    # a holds one period from t1 to t3 at 0.75. b comes in at t2 and asks for 0.5 each time.
    owns = {"a": ["t0", "t3"], "b": ["t2", "t3", "t4"]}
    p = pooled(T, owns, {"a": [0.0, 0.75], "b": [0.5] * 3},
               {"a": _excess(["t0", "t3"], [0.0, 0.06]), "b": [0.0] * 5}, NO_BILLS)  # fmt: skip
    # b gets only the 0.25 that a leaves free, until a's period ends after t3.
    assert p.path["a"] == pytest.approx((0.0, 1.0, 1.0, 1.0, 0.0))
    assert p.path["b"] == pytest.approx((0.0, 0.0, 0.5, 0.5, 1.0))
    assert p.returns[3] == pytest.approx(0.06)  # a's whole period, booked at its end
    assert p.scaled == (False, False, True, True, False)
    assert p.exposures == pytest.approx((0.0, 0.75, 1.0, 1.0, 0.5))


def test_requests_made_at_the_same_time_share_the_pool_pro_rata():
    owns = {"a": ["t0", "t3"], "b": T}
    p = pooled(T, owns, {"a": [0.0, 0.75], "b": [0.5] * 5},
               {"a": _excess(["t0", "t3"], [0.0, 0.06]), "b": [0.0] * 5}, NO_BILLS)  # fmt: skip
    # At t1, a's period and b's both start: they ask for 1.25, so each gets 0.8 of its request.
    assert p.path["a"] == pytest.approx((0.0, 0.8, 0.8, 0.8, 0.0))
    assert p.path["b"] == pytest.approx((1.0, 0.8, 0.8, 0.8, 1.0))
    assert p.returns[3] == pytest.approx(0.048)


def test_the_cap_limits_each_request():
    p = pooled(T, {"a": T}, {"a": [1.0] * 5}, {"a": [0.02] * 5}, NO_BILLS, cap=0.25)
    assert p.path["a"] == (0.25,) * 5 and p.exposures == (0.25,) * 5
    assert p.returns == pytest.approx((0.005,) * 5)


def test_an_idle_sleeve_holds_no_capital_and_leaves_its_last_positions_at_their_size():
    owns = {"a": T, "b": T}
    p = pooled(T, owns, {"a": [1.0, 0.0, 0.0, 1.0, 1.0], "b": [1.0] * 5},
               {"a": [0.0, -0.002, 0.0, 0.0, 0.0], "b": [0.01] * 5}, NO_BILLS)  # fmt: skip
    # At t1, a is out of the market, so b alone takes the pool. a's cost of leaving, at t1,
    # counts at a's last size, 0.5.
    assert p.path["a"] == pytest.approx((0.5, 0.5, 0.5, 0.5, 0.5))
    assert p.path["b"] == pytest.approx((0.5, 1.0, 1.0, 0.5, 0.5))
    assert p.returns[1] == pytest.approx(0.01 - 0.001)
    assert p.exposures == pytest.approx((1.0, 1.0, 1.0, 1.0, 1.0))


def test_a_sleeve_outside_its_dates_holds_cash_and_frees_its_capital():
    owns = {"a": ["t0", "t1"], "b": T}
    p = pooled(T, owns, {"a": [1.0, 1.0], "b": [1.0] * 5},
               {"a": [0.01, 0.01, 0, 0, 0], "b": [0.02] * 5}, NO_BILLS)  # fmt: skip
    assert p.path["a"] == (0.5, 0.5, 0.0, 0.0, 0.0)
    assert p.path["b"] == (0.5, 0.5, 1.0, 1.0, 1.0)
    assert p.demands["a"] == (1.0, 1.0, 0.0, 0.0, 0.0)


def test_a_new_size_while_in_the_market_pays_the_charge_and_entry_and_exit_pay_none():
    calls = []

    def charge(sid, k, moved):
        calls.append((sid, k, moved))
        return 0.001 * moved

    owns = {"a": T, "b": ["t2", "t3"]}
    p = pooled(T, owns, {"a": [1.0, 1.0, 1.0, 1.0, 0.0], "b": [1.0, 1.0]},
               {"a": [0.0] * 5, "b": [0.0] * 5}, NO_BILLS, charge=charge)  # fmt: skip
    # a goes from 1 to 0.5 at t2, when b comes in. b leaves after t3. At t4, a's exposure is
    # 0, so it keeps 0.5 and pays nothing.
    assert calls == [("a", 2, pytest.approx(0.5))]
    assert p.returns[2] == pytest.approx(-0.0005)
    assert p.path["a"] == (1.0, 1.0, 0.5, 0.5, 0.5)


def test_without_a_charge_a_new_size_is_free():
    p = pooled(T, {"a": T, "b": ["t2"]}, {"a": [1.0] * 5, "b": [1.0]},
               {"a": [0.0] * 5, "b": [0.0] * 5}, NO_BILLS)  # fmt: skip
    assert p.returns == (0.0,) * 5


def test_the_charge_is_a_share_of_the_pool_as_it_has_grown():
    moved = []
    p = pooled(T, {"a": T, "b": ["t2"]}, {"a": [1.0] * 5, "b": [1.0]},
               {"a": [1.0, 0, 0, 0, 0], "b": [0.0] * 5}, NO_BILLS,
               charge=lambda _s, _k, m: moved.append(m) or 0.02)  # fmt: skip
    assert p.returns[0] == pytest.approx(1.0)
    assert moved[0] == pytest.approx(1.0)  # half of the pool, which has doubled
    assert p.returns[2] == pytest.approx(-0.01)


# The no-trade band and ruin (#3506)


def _capped(demands, charge):
    """One sleeve at a cap of 0.5, with no returns: its multiplier is 0.5 over its demand."""
    return pooled(T, {"a": T}, {"a": demands}, {"a": [0.0] * 5}, NO_BILLS, cap=0.5, charge=charge)


def test_a_rise_in_the_multiplier_inside_the_band_is_not_made_and_pays_nothing():
    calls = []
    # 0.5 / 0.96 is a rise of 4.2% on the multiplier of 0.5: inside the band of 5%.
    p = _capped([1.0, 0.96, 0.96, 1.0, 1.0], lambda s, k, m: calls.append((s, k, m)) or 0.0)
    assert calls == []
    assert p.path["a"] == (0.5,) * 5
    # It holds its old size, 0.5 of 0.96, and not its grant of 0.5.
    assert p.exposures == pytest.approx((0.5, 0.48, 0.48, 0.5, 0.5))


def test_the_band_holds_the_old_multiplier_and_a_rise_up_to_its_edge():
    assert within(0.5, 0.5) and within(0.5, 0.5 * (1 + BAND))
    assert not within(0.5, 0.5 * (1 + BAND) + 1e-9) and not within(0.5, 0.5 - 1e-9)


def test_a_sleeve_back_from_idle_takes_its_new_size_even_inside_the_band():
    calls = []
    # At t1 the sleeve is idle and holds no capital. At t2 it comes back at 0.5 / 0.98, a
    # rise of 2% on its last multiplier. It is a new entry, so it takes that size for free.
    p = _capped([1.0, 0.0, 0.98, 0.98, 0.98], lambda s, k, m: calls.append((s, k, m)) or 0.0)
    assert calls == []
    assert p.path["a"] == pytest.approx((0.5, 0.5, 0.5 / 0.98, 0.5 / 0.98, 0.5 / 0.98))


def test_an_idle_sleeve_leaves_its_capital_to_a_sleeve_that_starts_in_its_period():
    # a is idle over one period from t1 to t3. b starts a new period at each time.
    owns = {"a": ["t0", "t3"], "b": T}
    p = pooled(T, owns, {"a": [1.0, 0.0], "b": [1.0] * 5}, {"a": [0.0] * 5, "b": [0.01] * 5},
               NO_BILLS)  # fmt: skip
    # At t0 they share the pool. Over a's idle period, b takes all of it.
    assert p.path["b"] == pytest.approx((0.5, 1.0, 1.0, 1.0, 1.0))


def test_a_rise_past_the_band_and_a_fall_that_the_grant_forces_pay_the_charge():
    calls = []
    # 0.5 / 0.94 is a rise of 6.4%: past the band. Then 0.5 / 1.0 is a fall back to 0.5.
    # Then 0.5 / 1.02 is a fall of 2%: inside the band, but the grant can't hold the old size.
    p = _capped([1.0, 0.94, 1.0, 1.02, 1.02], lambda s, k, m: calls.append((s, k, m)) or 0.0)
    assert [k for _s, k, _m in calls] == [1, 2, 3]
    assert p.path["a"] == pytest.approx((0.5, 0.5 / 0.94, 0.5, 0.5 / 1.02, 0.5 / 1.02))
    assert p.exposures == pytest.approx((0.5,) * 5)


def test_a_loss_of_more_than_the_pool_ruins_it_and_it_then_holds_nothing():
    # a's last period ends at t3, so at t4 it has no demand.
    p = pooled(T, {"a": T[:4]}, {"a": [1.0] * 4}, {"a": [0.1, -1.5, 0.2, 0.0, 0.0]},
               [0.001] * 5)  # fmt: skip
    assert p.returns == pytest.approx((0.101, -1.0, 0.0, 0.0, 0.0))
    assert p.path["a"] == (1.0, 1.0, 0.0, 0.0, 0.0)
    assert p.exposures == (1.0, 1.0, 0.0, 0.0, 0.0)
    assert p.scaled == (False,) * 5
    assert p.demands["a"] == (1.0, 1.0, 1.0, 1.0, 0.0)


def test_a_fixed_charge_never_takes_the_pool_below_its_sleeve_less_the_charge():
    # The sleeve loses at each period. Its demand swings past the cap, so its multiplier
    # moves past the band at each period. Each move pays a fixed 0.01 of the start. As the
    # pool falls, that charge is a larger share of the pool.
    fixed, loss = 0.01, -0.3
    calls = []
    p = pooled(T, {"a": T}, {"a": [1.0, 0.6, 1.0, 0.6, 1.0]}, {"a": [loss] * 5}, NO_BILLS,
               cap=0.5, charge=lambda _s, k, _m: calls.append(k) or fixed)  # fmt: skip
    assert calls == [1, 2, 3, 4]
    wealth = 1.0
    for j, r in enumerate(p.returns):
        charged = fixed if j in calls else 0.0
        assert r == pytest.approx(p.path["a"][j] * loss - charged / wealth)
        assert r >= loss - charged / wealth
        wealth *= 1 + r
    assert 0.0 < wealth < 0.5


# The evaluation


def _times(days):
    return [datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat() for d in days]


def test_a_betting_portfolio_weighs_its_sleeves_by_the_shared_pool():
    days = [date(2025, 1, 6) + timedelta(days=k) for k in range(30)]
    bills = [{"time": t, "seen_at": t, "values": {"value": 4.0}} for t in _times(days)]
    a_times, b_times = _times(days[::2]), _times(days[1::2])
    a = _rep(a_times, [0.01 * (-1) ** k for k in range(15)], exposures=[0.25] * 15, bets=15)
    b = _rep(b_times, [0.02 * (-1) ** k for k in range(15)], exposures=[0.5] * 15, bets=15)
    p = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("b", None)),
                  weighting=SHARED_POOL)  # fmt: skip
    ev = betting_portfolios.evaluate(p, {"a": a, "b": b}, "daily", NOW, bill_records=bills)
    # Their requests fit, so each takes all it asks for on each of its 29 days of 30.
    held = 29 / 30
    assert ev.weights == pytest.approx({"a": held, "b": held})
    assert ev.metrics["capital used a"].value == pytest.approx(0.25 * held)
    assert ev.metrics["capital used b"].value == pytest.approx(0.5 * held)
    assert ev.metrics[capital.SCALED_DOWN].value == 0.0
    rows = list(ev.series)
    grown = [r - bill for _t, r, bill in rows]
    assert grown[0] == pytest.approx(0.01) and grown[1] == pytest.approx(0.02)
    assert {"contribution a return", "contribution b return"} <= set(ev.metrics)
    capped = betting_portfolios.evaluate(
        Portfolio("p", "P", "D", "prelive", p.holdings, weighting=SHARED_POOL, cap=0.125),
        {"a": a, "b": b}, "daily", NOW, bill_records=bills)  # fmt: skip
    assert capped.weights == pytest.approx({"a": 0.5 * held, "b": 0.25 * held})


def test_another_weighting_reports_no_pool_and_the_pool_never_rebalances():
    days = [date(2025, 1, 6) + timedelta(days=k) for k in range(4)]
    a = _rep(_times(days), [0.01, -0.01, 0.01, -0.01], exposures=[0.5] * 4, bets=4)
    held = (Holding("a", None),)
    ev = betting_portfolios.evaluate(Portfolio("p", "P", "D", "prelive", held), {"a": a},
                                     "daily", NOW)  # fmt: skip
    assert capital.SCALED_DOWN not in ev.metrics and "capital used a" not in ev.metrics
    shared = Portfolio("p", "P", "D", "prelive", held, weighting=SHARED_POOL)
    with pytest.raises(ValueError, match="doesn't rebalance"):
        betting_portfolios.rebalance(shared, {"a": [0.1]})


def test_weighed_charges_a_move_and_reports_the_pool():
    a = SimpleNamespace(times=tuple(T), exposures=(1.0,) * 5)
    b = SimpleNamespace(times=("t2",), exposures=(1.0,))
    excess = {"a": [0.0] * 5, "b": [0.0] * 5}
    returns, used, path, report = weighed({"a": a, "b": b}, excess, T, NO_BILLS, None,
                                          lambda _s, _k, moved: 0.01 * moved)  # fmt: skip
    assert returns[2] == pytest.approx(-0.005)  # a moves half of the pool out, at 1%
    assert used == pytest.approx([1.0] * 5) and path["b"] == [0.0, 0.0, 0.5, 0.0, 0.0]
    assert report[capital.SCALED_DOWN].value == pytest.approx(0.2)
    assert report["capital used b"].value == pytest.approx(0.1)


def test_weighed_on_no_calendar_reports_nothing_scaled():
    returns, used, path, report = weighed({}, {}, [], [], None, None)
    assert (returns, used, path) == ([], [], {})
    assert report[capital.SCALED_DOWN].value == 0.0


def test_a_pool_doesn_t_resize_a_sleeve_that_it_serves_first():
    owns, asked = {"a": T, "b": T}, {"a": [0.75] * 5, "b": [0.0, 0.5, 0.0, 0.5, 0.0]}
    moved = []

    def charge(sid, j, money):
        moved.append(sid)
        return 0.0

    replays = {s: SimpleNamespace(times=T, exposures=x) for s, x in asked.items()}
    excess = {s: [0.0] * 5 for s in owns}
    even = weighed(replays, excess, T, NO_BILLS, None, charge, PoolSpec())[2]
    assert min(even["a"]) == pytest.approx(0.8) and set(moved) == {"a"}
    moved.clear()
    kept = weighed(replays, excess, T, NO_BILLS, None, charge, PoolSpec(first=("a",)))[2]
    assert kept["a"] == [1.0] * 5 and not moved
    assert kept["b"][1] == kept["b"][3] == pytest.approx(0.5)
