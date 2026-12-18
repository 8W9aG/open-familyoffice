"""The shared pool of capital for sleeves of every kind (#3482)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from types import SimpleNamespace

import pytest

from open_familyoffice import betting_portfolios, capital
from open_familyoffice.pooling.sleeve_pool import grants, pooled, spans, weighed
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
    # a goes from 1 to 0.5 at t2, when b comes in; b leaves after t3 and a goes back to 1 at
    # t4, where its exposure is 0, so it keeps 0.5 and pays nothing.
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
