"""The purchases of a bar use only the cash that its filled sales leave (#4243)."""

# Reads data: open_familyoffice

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import climb, portfolios, price_sleeves
from open_familyoffice.costs import fills
from open_familyoffice.costs.costs import CHECKED, CostModel
from open_familyoffice.evaluation import harness, searched
from open_familyoffice.evaluation.harness import Market, Settings, simulate
from open_familyoffice.evaluation.stats import fragility
from tests.test_harness import FREE as FREE_VENUE
from tests.test_portfolios import AT, TARGETS, _world

T0 = datetime(2024, 1, 2, tzinfo=UTC)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.test", "2026-01-01", CHECKED)


# The cash that the purchases of a bar can use (#4243)


def _afford(weights, target, retry, limit=1.0):
    """The weights, orders and waiting targets after ``afford``, at 100 units a unit of weight."""
    orders = {t: 100 * w for t in weights | target
              if (w := target.get(t, 0.0) - weights.get(t, 0.0))}  # fmt: skip
    target, retry = dict(target), dict(retry)
    fills.afford(orders, target, weights, retry, limit)
    return pytest.approx(target), pytest.approx(orders), retry


def test_the_purchases_share_the_cash_that_a_cut_sale_leaves():
    # A's sale was cut at 0.7, so B and C get 0.3 of the 0.9 that they ask for.
    target, orders, retry = _afford({"A": 1.0}, {"A": 0.7, "B": 0.6, "C": 0.3}, {"A": 0.1})
    assert target == {"A": 0.7, "B": 0.2, "C": 0.1}
    assert orders == {"A": -30.0, "B": 20.0, "C": 10.0}
    assert retry == {"A": 0.1, "B": 0.6, "C": 0.3}


def test_a_purchase_waits_at_its_own_target_when_the_cap_cut_it_too():
    _, _, retry = _afford({"A": 1.0}, {"A": 0.9, "B": 0.5}, {"A": 0.0, "B": 1.0})
    assert retry == {"A": 0.0, "B": 1.0}


def test_purchases_within_the_limit_or_a_rounding_above_it_do_not_change():
    for more in (0.0, 5e-10):
        target, orders, retry = _afford({"A": 1.0}, {"A": 0.5, "B": 0.5 + more}, {"A": 0.0})
        assert target == {"A": 0.5, "B": 0.5 + more}
        assert retry == {"A": 0.0}
    assert _afford({"A": 1.0}, {"A": 0.9, "B": 1.0}, {"A": 0.0}, limit=2.0)[0] == {
        "A": 0.9, "B": 1.0}  # fmt: skip


def test_a_bar_with_no_cash_buys_nothing_and_sells_nothing_to_make_room():
    # A short drifted to 1.2, above the limit of 1. B isn't held, and C keeps its drifted weight.
    for a in (-1.2, -0.9):
        orders, target = {"B": 50.0, "C": 10.0}, {"A": a, "B": 0.5, "C": 0.2}
        retry = {"C": 0.2}
        fills.afford(orders, target, {"A": a, "C": 0.1}, retry, 1.0)
        assert (orders, target, retry) == ({}, {"A": a, "C": 0.1}, {})


def test_the_rest_of_a_purchase_ends_when_no_sale_is_waiting():
    # C drifted up while B's own purchase waited, so no more cash is on its way.
    target, orders, retry = _afford({"B": 0.1, "C": 0.7}, {"B": 0.5, "C": 0.7}, {"B": 0.6})
    assert target == {"B": 0.3, "C": 0.7}
    assert orders == {"B": 20.0}
    assert retry == {}


def test_a_flip_sells_in_full_and_opens_its_new_side_with_the_cash_left():
    # A's sale stays at 0.6. B sells its long of 0.4, and then opens a short of 0.4, not 0.8.
    target, orders, retry = _afford({"A": 0.6, "B": 0.4}, {"A": 0.6, "B": -0.8}, {"A": 0.0})
    assert target == {"A": 0.6, "B": -0.4}
    assert orders == {"B": -80.0}
    assert retry == {"A": 0.0, "B": -0.8}


def test_a_waiting_flip_is_a_sale_that_gives_cash():
    _, _, retry = _afford({"A": 0.9}, {"A": 0.8, "B": 0.5}, {"A": -0.5})
    assert retry == {"A": -0.5, "B": 0.5}


def _swap(policy, *, volume=None, leverage=1.0, maker=False, days=12, horizon=None):
    """A run of ``policy`` on A and B at a flat price of 100, where only A's volume is thin."""
    times = [T0 + timedelta(days=d) for d in range(days)]
    flat = {k: dict.fromkeys(times, 100.0) for k in "AB"}
    lows = {k: dict.fromkeys(times, 99.0) for k in "AB"}  # purchases trade through, sales touch
    m = Market(times, flat, {"A": {}, "B": {}}, {"A": {}, "B": {}},
               volumes={"A": dict.fromkeys(times[1:], volume)} if volume else {},
               highs=flat, lows=lows)  # fmt: skip
    return simulate(m, policy(times), FREE, 100_000.0, horizon, leverage=leverage, maker=maker)


def test_a_rotation_out_of_a_thin_ticker_buys_only_what_it_sold():
    # The issue's example: each bar lets 100 units of A go, which is 10% of the position.
    def policy(times):
        return lambda now, _w: {"A": 1.0} if now == times[0] else {"B": 1.0}

    run = _swap(policy, volume=1_000.0)
    assert [h.get("A", 0.0) for h in run.held] == pytest.approx([max(1 - d / 10, 0)
                                                                 for d in range(11)])  # fmt: skip
    assert [sum(h.values()) for h in run.held] == pytest.approx([1.0] * 11)
    assert run.held[-1] == pytest.approx({"B": 1.0})
    assert run.financing == 0


def test_the_purchase_goes_on_between_two_actions():
    def policy(times):
        return lambda now, _w: {"A": 1.0} if now == times[0] else {"B": 1.0}

    run = _swap(policy, volume=1_000.0, days=28, horizon="weekly")
    start = next(i for i, h in enumerate(run.held) if h.get("B"))
    assert [h["B"] for h in run.held[start : start + 10]] == pytest.approx(
        [d / 10 for d in range(1, 11)])  # fmt: skip


def test_a_levered_run_and_a_policy_that_asks_for_more_keep_their_exposure():
    def policy(times):
        return lambda now, _w: {"A": 1.0} if now == times[0] else {"B": 1.0}

    levered = _swap(policy, volume=1_000.0, leverage=1.5)
    assert levered.held[1] == pytest.approx({"A": 0.9, "B": 0.6})
    double = _swap(lambda _times: lambda _now, _w: {"A": 1.0, "B": 1.0})
    assert double.held[0] == {"A": 1.0, "B": 1.0}


def test_an_unfilled_maker_sale_leaves_no_cash_for_the_purchase():
    def policy(times):
        return lambda now, _w: {"A": 1.0} if now == times[0] else {"B": 1.0}

    run = _swap(policy, maker=True)
    assert all(h == {"A": 1.0} for h in run.held)
    assert run.unfilled == len(run.held) - 1


# Each caller gives the unit's own cap


@pytest.fixture
def caps(monkeypatch):
    """The ``leverage`` of each run that the package simulates, in order. None is the default."""
    seen, real = [], harness.simulate

    def spy(*args, **kwargs):
        seen.append(kwargs.get("leverage"))
        return real(*args, **kwargs)

    for module in (harness, portfolios, price_sleeves, climb):
        monkeypatch.setattr(module, "simulate", spy)
    return seen


def _levered():
    """The portfolio tests' world, with the caps 1.5 for ``a`` and 2 for ``b``."""
    reg, p, records = _world()
    for sid, cap in (("a", 1.5), ("b", 2.0)):
        reg.strategies[sid] = replace(reg.strategies[sid], leverage=cap)
    return reg, p, records


def test_a_strategy_s_own_run_has_its_cap(caps):
    reg, _, records = _levered()
    harness.evaluate(reg, records, reg.strategies["a"], TARGETS["a"], AT, Settings(FREE_VENUE))
    assert caps[0] == 1.5
    assert set(caps[1:]) == {None, 1.5}  # the benchmarks are unlevered, the crisis reruns aren't


def test_a_portfolio_has_its_members_highest_cap_and_each_member_its_own(caps):
    reg, p, records = _levered()
    portfolios.simulated_portfolio(reg, records, p, TARGETS, AT, Settings(FREE_VENUE))
    assert [c for c in caps if c][:3] == [2.0, 1.5, 2.0]  # the crisis reruns come after
    assert caps[0] == 2.0


def test_a_climb_and_a_sleeve_run_each_strategy_at_its_cap(caps):
    reg, _, records = _levered()
    climb.alone_runs(reg, records, ["a", "b"], TARGETS, AT, Settings(FREE_VENUE))
    assert caps == [1.5, 2.0]
    caps.clear()
    price_sleeves.sleeve(reg, records, reg.strategies["a"], TARGETS["a"], AT, Settings(FREE_VENUE))
    assert caps[0] == 1.5


def test_a_search_point_and_the_crisis_reruns_have_the_unit_s_cap(caps, monkeypatch):
    reg, p, records = _levered()
    s, settings = reg.strategies["a"], Settings(FREE_VENUE)
    m = harness.strategy_market(reg, records, s, AT, settings)
    monkeypatch.setattr(searched, "point_targets", lambda _p: TARGETS["a"])
    run = searched.point(reg, records, s, m, settings)
    monkeypatch.setattr(fragility, "probe", lambda _run, sm, sr, _src, rerun: rerun(sm, sr) and {})
    fragility.for_strategy(run, m, records, reg, s, TARGETS["a"], settings)
    whole, _, _ = portfolios.portfolio_market(reg, records, p, AT, settings)
    fragility.for_portfolio(run, whole, records, reg, p, TARGETS, settings)
    assert caps == [1.5, 1.5, 2.0]
