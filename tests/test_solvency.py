"""Ruin, the retry of a capped fill, and the cap of a future in contracts (#1069)."""

import math
import random
from dataclasses import replace
from types import SimpleNamespace

import pytest

from open_familyoffice.costs import fills, futures
from open_familyoffice.evaluation.evaluation import WARNING, Estimate
from open_familyoffice.evaluation.harness import CAPITAL, Settings, simulate
from open_familyoffice.evaluation.harness_checks import _warnings
from open_familyoffice.evaluation.stats.stress import PARTICIPATION, liquidity
from tests.test_harness import FLAT, FREE, _registry
from tests.test_stress import _market

# The rest of a capped fill trades at the next bar


def test_a_capped_entry_trades_its_rest_at_the_next_bar_not_the_next_action():
    m = _market({"A": [100.0] * 40}, {"A": [50.0] * 40})  # 5 shares a bar: 10% of 50
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0, "monthly")
    # 10 shares wanted on 1 September: 5 then, and the other 5 on 2 September.
    assert [h["A"] for h in run.held[:3]] == [pytest.approx(0.5), pytest.approx(1.0),
                                              pytest.approx(1.0)]  # fmt: skip
    assert [t.day for t in run.trades] == [m.times[0].date(), m.times[1].date()]
    assert [t.quantity for t in run.trades] == [pytest.approx(5.0), pytest.approx(5.0)]
    assert run.capped == 1


def test_a_capped_exit_finishes_on_the_next_bars_and_leaves_no_weight_behind():
    volumes = [1000.0] + [50.0] * 39
    m = _market({"A": [100.0] * 40}, {"A": volumes})
    # Bought whole on 1 September, sold on 1 October into 5 shares a bar.
    run = simulate(m, lambda n, _w: {"A": 1.0} if n.month == 9 else {}, FREE, 1000.0, "monthly")
    october = m.times.index(next(t for t in m.times if t.month == 10))
    assert run.held[october] == {"A": pytest.approx(0.5)}
    assert run.held[october + 1] == {} and run.held[-1] == {}
    assert [t.quantity for t in run.trades] == [pytest.approx(10.0), pytest.approx(-5.0),
                                                pytest.approx(-5.0)]  # fmt: skip
    assert run.capped == 1


def test_the_policy_s_next_action_replaces_a_retry():
    m = _market({"A": [100.0] * 3}, {"A": [20.0] * 3})  # 2 shares a bar
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)  # it acts at every bar
    assert run.capped == 2 and run.held[-1]["A"] == pytest.approx(0.4)


def test_a_policy_s_weight_of_0_is_kept_when_it_acts():
    m = _market({"A": [100.0] * 3, "B": [10.0] * 3}, {"A": [20.0] * 3})
    run = simulate(m, lambda _n, _w: {"A": 1.0, "B": 0.0}, FREE, 1000.0)
    assert all(h["B"] == 0.0 for h in run.held)


def test_a_policy_s_weight_of_0_is_kept_when_it_acts_after_a_retry():
    m = _market({"A": [100.0] * 3}, {"A": [20.0] * 3})  # 2 shares a bar
    run = simulate(m, lambda n, _w: {"A": 1.0 if n == m.times[0] else 0.0}, FREE, 1000.0)
    assert run.capped == 1 and run.held[1] == {"A": 0.0}  # its own 0, not a finished retry


# A long-short futures book on a horizon longer than its bars


def _futures_book(seed):
    """Three futures, daily for two years, with thin volume on two of them."""
    r, days = random.Random(seed), 500
    closes = {"GC": [400.0], "HG": [1.0], "SI": [5.0]}
    for _ in range(days - 1):
        for t, c in closes.items():
            c.append(c[-1] * math.exp(r.gauss(0.002 if t == "HG" else 0.0, 0.03)))
    volumes = {"GC": [1.0] * days, "HG": [5.0] * days, "SI": [2.0] * days}
    m = _market(closes, volumes)
    return replace(m, multipliers={"GC": 100.0, "HG": 25_000.0, "SI": 5_000.0})


def _momentum(m):
    """Long the best and short the worst of the last 20 bars, as #1068's rule does."""

    def policy(now, _drifted):
        i = m.times.index(now)
        if i < 20:
            return {}
        past = {t: c[now] / c[m.times[i - 20]] for t, c in m.closes.items()}
        order = sorted(past, key=past.get)
        return {order[-1]: 0.5, order[0]: -0.5}

    return policy


@pytest.mark.parametrize("seed", range(5))
def test_a_long_short_futures_book_never_trades_with_no_capital(seed):
    m = _futures_book(seed)
    run = simulate(m, _momentum(m), FLAT, CAPITAL, "quarterly")
    wealth = CAPITAL
    for r in run.returns:
        assert r >= -1.0
        wealth *= 1 + r
        assert wealth >= 0.0
    assert all(math.isfinite(t.quantity) and t.price > 0 for t in run.trades)
    assert len(run.returns) == len(m.times) - 1
    assert run.capped > 0  # the thin bars cut some fills, and the harness retried them


def test_a_book_that_drifts_far_short_is_ruined_not_carried_on():
    m = _market({"A": [100.0] * 3 + [100.0 * 1.05**i for i in range(1, 60)]})
    run = simulate(m, lambda _n, _w: {"A": -1.0}, FREE, 1000.0, "quarterly")
    assert run.ruined is not None
    stop = [t for t in run.times].index(run.ruined)
    assert run.returns[stop] == -1.0
    assert set(run.returns[stop + 1 :]) == {0.0}
    assert all(h == {} for h in run.held[stop + 1 :])


# Ruin


def test_a_period_that_leaves_exactly_no_capital_ruins_the_run():
    m = _market({"A": [100.0, 100.0, 200.0, 300.0, 300.0]})
    run = simulate(m, lambda _n, _w: {"A": -1.0}, FREE, 1000.0)
    # Day 1 to 2: the short loses exactly all the capital, and 1 + gross is 0.
    assert run.returns == (0.0, -1.0, 0.0, 0.0)
    assert run.ruined == m.times[2].isoformat()
    assert run.held[2:] == ({}, {})
    assert [t.day for t in run.trades] == [m.times[0].date()]


def test_a_loss_over_all_the_capital_stops_at_minus_100_percent():
    m = _market({"A": [100.0, 250.0, 250.0, 250.0]})
    m = replace(m, cash={m.times[1]: 0.001, m.times[2]: 0.002})
    run = simulate(m, lambda _n, _w: {"A": -1.0}, replace(FLAT, borrow_fee=0.01), 1000.0)
    assert run.returns == (-1.0, 0.0, 0.0)
    assert run.ruined == m.times[1].isoformat()
    assert run.bills == (0.001, 0.002, 0.0)  # each period after the ruin keeps its bill rate
    assert run.costs == 10.0  # the one fill, at the flat 10
    assert run.turnover == pytest.approx(1 / 3)
    assert run.financing > 0  # the short's borrow fee in the period of the ruin


@pytest.mark.parametrize(("rise", "lost"), [(150.0, 0.5), (199.95, 0.9995)])
def test_a_run_that_keeps_any_capital_is_not_ruined(rise, lost):
    m = _market({"A": [100.0, rise, rise]})
    run = simulate(m, lambda _n, _w: {"A": -1.0}, FREE, 1000.0)
    assert run.ruined is None and run.returns[0] == pytest.approx(-lost)


def test_a_ruined_run_gets_a_failed_ruin_check_and_another_run_gets_none():
    registry, s = _registry(["A"])
    m = _market({"A": [100.0, 250.0, 250.0]})
    ruined = simulate(m, lambda _n, _w: {"A": -1.0}, FREE, 1000.0)
    [check] = [c for c in _warnings(ruined, registry, ["A"], Settings(FREE), 1.0)
               if c.name == "ruin"]  # fmt: skip
    assert check.passed is False
    assert check.reason == (f"{WARNING} (#1069): the period to {m.times[1].isoformat()} lost all "
                            "the capital, so the run held nothing after it")  # fmt: skip
    kept = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert all(c.name != "ruin" for c in _warnings(kept, registry, ["A"], Settings(FREE), 1.0))


# A close at or below 0


def test_no_trade_is_sized_at_a_close_at_or_below_0():
    m = _market({"A": [100.0, -5.0, 10.0, 12.0], "B": [-1.0, 5.0, 5.0, 5.0]})
    run = simulate(m, lambda _n, _w: {"A": 0.5, "B": 0.25}, FREE, 1000.0)
    assert run.held[0] == {"A": 0.5}  # B can't be bought at −1
    # A is held at its drifted weight through the bar at −5: it makes no trade there.
    assert run.held[1]["A"] != 0.5 and run.held[1]["B"] == 0.25
    assert [(t.asset, t.day) for t in run.trades] == [
        ("A", m.times[0].date()), ("B", m.times[1].date()), ("A", m.times[2].date()),
        ("B", m.times[2].date()),
    ]  # fmt: skip
    assert all(t.quantity > 0 and t.price > 0 for t in run.trades[:2])


def test_hold_keeps_a_held_ticker_and_leaves_out_one_not_held():
    target = {"A": 0.5, "B": 0.5}
    fills.hold(target, {"A": 0.4, "C": 0.1}, "A")
    fills.hold(target, {"A": 0.4, "C": 0.1}, "B")
    assert target == {"A": 0.4}


# A future's volume counts contracts


def test_a_future_is_capped_in_contracts_not_points():
    m = replace(_market({"HG": [2.0, 2.0]}, {"HG": [100.0, 100.0]}),
                multipliers={"HG": 25_000.0})  # fmt: skip
    t = m.times[0]
    # 2 contracts (50,000 pounds) of 100 traded: 2% of the bar, not capped.
    assert fills.capped(m, "HG", t, 50_000.0) == (50_000.0, pytest.approx(0.02))
    # 20 contracts: capped at 10% of 100, which is 10 contracts.
    assert fills.capped(m, "HG", t, 500_000.0) == (pytest.approx(250_000.0), pytest.approx(0.2))
    # A volume under 1 still caps: half a share traded, so a twentieth of a share fills.
    thin = _market({"A": [100.0, 100.0]}, {"A": [0.5, 0.5]})
    assert fills.capped(thin, "A", t, 10.0) == (pytest.approx(0.05), pytest.approx(20.0))
    assert futures.contracts(m, "HG", 25_000.0) == 1.0 and futures.contracts(m, "X", 3.0) == 3.0


def test_liquidity_counts_a_future_s_position_in_contracts():
    m = replace(_market({"GC": [400.0] * 3}, {"GC": [10.0] * 3}), multipliers={"GC": 100.0})
    run = simulate(m, lambda _n, _w: {"GC": 1.0}, FREE, 40_000.0)  # 100 ounces: 1 contract
    out = liquidity(run, m, 40_000.0)
    assert out["max share of daily volume"] == Estimate(pytest.approx(0.1))
    assert out["days to exit"] == Estimate(pytest.approx(0.1 / PARTICIPATION))
    assert run.capped == 0


# A capped fill never carries a position past its aim (#1223)


def test_a_partial_fill_stays_between_what_was_held_and_the_aim():
    assert fills.partial(0.5, -0.6, 0.0) == 0.0  # an exit can't cross into a short
    assert fills.partial(0.5, -0.2, 0.0) == pytest.approx(0.3)
    assert fills.partial(-0.5, 0.6, 0.0) == 0.0  # nor a cover into a long
    assert fills.partial(0.0, 0.7, 0.5) == 0.5  # an entry can't overshoot its aim
    assert fills.partial(0.5, -0.8, -0.5) == pytest.approx(-0.3)  # a chosen flip still crosses
    assert fills.partial(0.5, -1.2, -0.5) == -0.5


def test_a_capped_exit_after_costs_leaves_a_long_only_run_long(monkeypatch):
    """A sale capped just short of every unit held never crosses into a short.

    Costs make the drifted weight a little less than the units held are worth. So a sale
    sized by the units could move more than the weight.
    """
    real = fills.capped
    monkeypatch.setattr(
        fills, "capped", lambda m, t, s, q, _side: (real(m, t, s, q)[0] * 0.9999, 0.5)
    )
    m = _market({"A": [100.0] * 40}, {"A": [1e6] * 40})
    fee = replace(FREE, fee=lambda price, quantity, maker=False: 0.001 * price * quantity)
    run = simulate(m, lambda n, _w: {"A": 1.0} if n.month == 9 else {}, fee, CAPITAL, "monthly")
    assert not run.short
    assert min(w for held in run.held for w in held.values()) >= 0.0


def test_a_price_below_1_but_above_0_still_trades():
    m = _market({"A": [0.5] * 40}, {"A": [1e9] * 40})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, CAPITAL, "monthly")
    assert run.trades and run.trades[0].price == 0.5


# A bar of volume 0 in a ticker that reports volume fills nothing (#2646)


def test_capped_fills_nothing_on_a_bar_of_0_once_the_ticker_reports_volume():
    m = _market({"A": [100.0] * 4, "FX": [1.0] * 4},
                {"A": [0.0, 50.0, 0.0, 50.0], "FX": [0.0] * 4})  # fmt: skip
    t0, t1, t2, _ = m.times
    assert m.reported == {"A": t1}
    assert fills.capped(m, "A", t0, 10.0) == (10.0, None)  # no volume reported yet
    assert fills.capped(m, "A", t2, 10.0) == (0.0, None)  # nothing traded in the bar
    assert fills.capped(m, "FX", t2, 10.0) == (10.0, None)  # a pair reports no volume
    assert fills.capped(replace(m, volumes={}), "A", t2, 10.0) == (10.0, None)


def test_an_entry_on_a_bar_of_0_makes_no_trade_and_trades_at_the_next_bar():
    m = _market({"A": [100.0] * 5}, {"A": [1000.0, 0.0, 1000.0, 1000.0, 1000.0]})
    run = simulate(m, lambda n, _w: {"A": 1.0} if n != m.times[0] else {}, FREE, 1000.0)
    assert run.held[1] == {} and run.held[2] == {"A": pytest.approx(1.0)}
    assert [t.day for t in run.trades] == [m.times[2].date()]
    assert (run.capped, run.unvolumed) == (1, 0)


def test_a_bar_of_0_before_the_first_volume_still_fills_in_full():
    m = _market({"A": [100.0] * 3}, {"A": [0.0, 1000.0, 1000.0]})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert [t.quantity for t in run.trades] == [pytest.approx(10.0)]
    assert (run.capped, run.unvolumed) == (0, 1)


def test_an_exit_on_a_bar_of_0_waits_for_the_next_bar_with_volume():
    m0 = _market({"A": [100.0] * 40})
    october = m0.times.index(next(t for t in m0.times if t.month == 10))
    volumes = [1000.0] * 40
    volumes[october] = 0.0
    m = _market({"A": [100.0] * 40}, {"A": volumes})
    run = simulate(m, lambda n, _w: {"A": 1.0} if n.month == 9 else {}, FREE, 1000.0, "monthly")
    assert run.held[october] == {"A": pytest.approx(1.0)}
    assert run.held[october + 1] == {} and run.held[-1] == {}
    assert [t.quantity for t in run.trades] == [pytest.approx(10.0), pytest.approx(-10.0)]
    assert run.trades[-1].day == m.times[october + 1].date()


def test_a_bar_of_0_in_one_ticker_still_lets_the_others_trade():
    m = _market({"A": [100.0] * 4, "B": [100.0] * 4},
                {"A": [1000.0, 0.0, 1000.0, 1000.0], "B": [1000.0] * 4})  # fmt: skip
    run = simulate(m, lambda n, _w: {"A": 0.5, "B": 0.5} if n != m.times[0] else {}, FREE, 1000.0)
    assert run.held[1] == {"B": pytest.approx(0.5)}
    assert [(t.asset, t.day) for t in run.trades] == [("B", m.times[1].date()),
                                                        ("A", m.times[2].date())]  # fmt: skip


def test_the_cut_fills_are_counted_for_each_ticker_in_order():
    thin = {"B": [1000.0, 0.0, 0.0, 1000.0, 1000.0], "A": [1000.0, 0.0, 1000.0, 1000.0, 1000.0]}
    m = _market({"A": [100.0] * 5, "B": [100.0] * 5, "C": [100.0] * 5}, thin)
    want = {"A": 0.3, "B": 0.3, "C": 0.3}
    run = simulate(m, lambda n, _w: want if n != m.times[0] else {}, FREE, 1000.0)
    assert run.cuts == (("A", 1), ("B", 2))
    assert run.max_fill_share == pytest.approx(0.003)  # 3 shares of 1,000
    assert run.marks == {}  # no ticker is an offshore fund
    assert run.capped == 3


def _cut(periods, *cuts):
    return SimpleNamespace(returns=(0.0,) * periods, cuts=cuts)


def test_cut_check_names_each_ticker_cut_in_more_than_1_percent_of_the_periods():
    got = fills.cut_check(_cut(6446, ("6E", 645), ("GC", 64), ("HE", 700), ("SI", 65)))
    assert (got.name, got.passed) == ("cut fills", False)
    assert got.reason == (
        f"{WARNING} (#4191): the volume cap cut fills in many of the 6,446 periods, so the run "
        "held other weights than its rule wants: HE 700, 6E 645, SI 65"
    )
    tied = fills.cut_check(_cut(100, ("B", 2), ("A", 2)))
    assert tied.reason.endswith(": A 2, B 2")


def test_a_run_with_many_cut_fills_gets_the_warning_and_another_run_gets_none():
    registry, _ = _registry(["A"])
    thin = _market({"A": [100.0] * 5}, {"A": [1000.0, 0.0, 1000.0, 1000.0, 1000.0]})
    run = simulate(thin, lambda n, _w: {"A": 1.0} if n != thin.times[0] else {}, FREE, 1000.0)
    assert fills.cut_check(run) in _warnings(run, registry, ["A"], Settings(FREE), 1.0)
    whole = simulate(_market({"A": [100.0] * 5}), lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert all(c.name != "cut fills"
               for c in _warnings(whole, registry, ["A"], Settings(FREE), 1.0))  # fmt: skip


def test_cut_check_says_nothing_up_to_1_percent_of_the_periods():
    assert fills.cut_check(_cut(200, ("A", 2))) is None
    assert fills.cut_check(_cut(200)) is None


# An order of 0 units makes no trade (#2304)


def test_a_weight_that_rounds_to_0_units_makes_no_trade_and_the_run_goes_on():
    # 5e-324 of a capital of 10, at a price of 100, is a quantity that rounds to 0.
    m = _market({"A": [100.0] * 3, "B": [100.0] * 3})
    run = simulate(m, lambda _n, _w: {"A": 0.5, "B": 5e-324}, FREE, 10.0)
    assert [t.asset for t in run.trades] == ["A"]
    assert all("B" not in h for h in run.held)
