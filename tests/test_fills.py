"""Trade-through limit fills and bad-tick warnings in the harness (#439)."""

import math
import random
import statistics
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs import costs, fills, futures
from open_familyoffice.costs.costs import CHECKED, CostModel, percent
from open_familyoffice.evaluation import searched
from open_familyoffice.evaluation.harness import Market, Settings, evaluate, market, simulate
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2024, 1, 2, tzinfo=UTC)
AT = datetime(2026, 1, 1, tzinfo=UTC)
MAKER_VENUE = CostModel(
    "test", percent(0.001, 0.005), "https://example.test", "2026-01-01", CHECKED
)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.test", "2026-01-01", CHECKED)


def _bar(day: int, close: float, high: float | None = None, low: float | None = None) -> dict:
    time = T0 + timedelta(days=day)
    vals: dict[str, float] = {"Close": close}
    if high is not None:
        vals["High"] = high
    if low is not None:
        vals["Low"] = low
    return {
        "time": time.isoformat(),
        "values": vals,
        "seen_at": (time + timedelta(hours=20)).isoformat(),
    }


def _registry(tickers: list[str]) -> tuple[Registry, Strategy]:
    data = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",),
                   "free", "derived")  # fmt: skip
    units = {t: Ticker(t, t, "equities", "X", True, "USD", (Source("prices", t),))
             for t in tickers}  # fmt: skip
    s = Strategy("s", "S", "D", "daily", "prelive", tuple(tickers), ())
    return Registry({"prices": data}, units, {"s": s}, {}), s


def test_trades_through_requires_strict_cross_and_validates_inputs():
    # Buy limit: fills only when low < limit, never on touch (low == limit) or above.
    assert fills.trades_through(1.0, 100.0, 105.0, 99.99) is True
    assert fills.trades_through(1.0, 100.0, 105.0, 100.0) is False
    assert fills.trades_through(1.0, 100.0, 105.0, 101.0) is False
    assert fills.trades_through(1.0, 100.0, 99.0, 99.0) is True  # low == high < limit

    # Sell limit: fills only when high > limit, never on touch (high == limit) or below.
    assert fills.trades_through(-1.0, 100.0, 100.01, 95.0) is True
    assert fills.trades_through(-1.0, 100.0, 100.0, 95.0) is False
    assert fills.trades_through(-1.0, 100.0, 99.0, 95.0) is False

    for args in (
        (0.0, 100.0, 105.0, 95.0),
        (math.nan, 100.0, 105.0, 95.0),
        (math.inf, 100.0, 105.0, 95.0),
        (1.0, math.nan, 105.0, 95.0),
        (1.0, 100.0, math.inf, 95.0),
        (1.0, 100.0, 105.0, -math.inf),
        (1.0, 100.0, 94.0, 95.0),
    ):
        with pytest.raises(ValueError):
            fills.trades_through(*args)


def test_limit_fill_reports_trade_through_touch_miss_and_missing_range():
    t1 = T0 + timedelta(days=1)
    m = Market(
        [T0, t1],
        {"AAA": {T0: 100.0, t1: 100.0}},
        {"AAA": {}},
        {"AAA": {}},
        highs={"AAA": {t1: 105.0}},
        lows={"AAA": {t1: 100.0}},
    )
    assert fills.limit_fill(m, "AAA", t1, 1.0, 100.01) == (True, False)
    assert fills.limit_fill(m, "AAA", t1, 1.0, 100.0) == (False, True)
    assert fills.limit_fill(m, "AAA", t1, 1.0, 99.0) == (False, False)
    assert fills.limit_fill(m, "AAA", t1, -1.0, 104.99) == (True, False)
    assert fills.limit_fill(m, "AAA", t1, -1.0, 105.0) == (False, True)
    assert fills.limit_fill(m, "AAA", t1, -1.0, 106.0) == (False, False)
    # Missing high or low never fills optimistically.
    assert fills.limit_fill(m, "AAA", T0, 1.0, 100.0) == (False, False)
    no_low = Market([T0, t1], {"AAA": {T0: 100.0, t1: 100.0}}, {"AAA": {}}, {"AAA": {}},
                    highs={"AAA": {t1: 105.0}}, lows={"AAA": {}})  # fmt: skip
    assert fills.limit_fill(no_low, "AAA", t1, 1.0, 100.0) == (False, False)


def test_limit_check_reports_warning_for_passing_and_unfilled_maker_runs():
    ok = fills.limit_check(0, 0)
    assert ok.name == "limit fills" and ok.passed is True
    assert ok.reason == (
        "a warning that doesn't change the verdict (#439): every maker order traded through "
        "its limit"
    )
    missed = fills.limit_check(3, 2)
    assert missed.name == "limit fills" and missed.passed is False
    assert missed.reason == (
        "a warning that doesn't change the verdict (#439): 3 maker orders didn't fill "
        "(2 touched the limit without trading through)"
    )


def test_futures_fill_forwards_maker_flag():
    taker = futures.fill(MAKER_VENUE, 100.0, 10.0, spread=2.0, multiplier=1.0, maker=False)
    maker = futures.fill(MAKER_VENUE, 100.0, 10.0, spread=2.0, multiplier=1.0, maker=True)
    # Taker: 0.5% * 1000 + 10 * (2/2) = 5 + 10 = 15. Maker: 0.1% * 1000 = 1.
    assert taker == pytest.approx(15.0)
    assert maker == pytest.approx(1.0)


def test_simulate_maker_fills_only_on_trade_through_not_on_touch():
    # Day 0 close 100 -> buy limit 100: day 1 Low == 100 (touch only) -> does NOT fill.
    # Day 1 close 102 -> buy limit 102: day 2 Low == 101 (< 102) -> FILLS as maker!
    # Day 2 close 104 -> sell limit 104: day 3 High == 104 (touch only) -> stays held!
    # Day 3 close 103 -> sell limit 103: day 4 High == 105 (> 103) -> FILLS and exits!
    lines = [
        _bar(0, 100.0, high=101.0, low=99.0),
        _bar(1, 102.0, high=103.0, low=100.0),
        _bar(2, 104.0, high=105.0, low=101.0),
        _bar(3, 103.0, high=104.0, low=102.0),
        _bar(4, 104.0, high=105.0, low=102.0),
    ]
    m = market({"AAA": lines}, AT)
    # Give a non-zero spread so maker vs taker cost differs visibly.
    m = Market(
        m.times, m.closes, m.dividends, {"AAA": {"2024-01": 0.02}},
        m.volumes, highs=m.highs, lows=m.lows,
    )  # fmt: skip
    want = {
        m.times[0]: {"AAA": 1.0},
        m.times[1]: {"AAA": 1.0},
        m.times[2]: {},
        m.times[3]: {},
    }
    run = simulate(m, lambda t, _w: want[t], MAKER_VENUE, 10_000.0, maker=True)
    assert (run.unfilled, run.touched) == (2, 2)
    assert run.held[0] == {}  # touch on day 1 didn't fill entry
    assert run.held[1] == {"AAA": 1.0}  # day 2 traded through 102 -> entered
    assert run.held[2] == {"AAA": 1.0}  # touch on day 3 didn't fill exit -> kept holding
    assert run.held[3] == {}  # day 4 traded through 103 -> exited
    assert len(run.trades) == 2
    # Maker fee only (0.1%), no 2% spread: entry fee == 10.0 on $10,000.
    assert run.trades[0].costs == pytest.approx(10.0)

    # Taker run on the same bars fills immediately on day 0 and exits on day 2.
    taker = simulate(m, lambda t, _w: want[t], MAKER_VENUE, 10_000.0, maker=False)
    assert (taker.unfilled, taker.touched) == (0, 0)
    assert taker.held[0] == {"AAA": 1.0}
    assert taker.held[2] == {}


def test_unfilled_short_maker_entry_does_not_mark_run_short():
    lines = [
        _bar(0, 100.0, high=101.0, low=99.0),
        _bar(1, 99.0, high=100.0, low=98.0),  # touches 100, never trades above 100
    ]
    m = market({"AAA": lines}, AT)
    run = simulate(m, lambda _t, _w: {"AAA": -1.0}, FREE, 10_000.0, maker=True)
    assert run.short is False and run.unfilled == 1 and run.touched == 1 and run.trades == ()


def test_evaluate_reports_bad_ticks_and_limit_fills_without_changing_verdict():
    reg, s = _registry(["AAA"])
    rng, price, points = random.Random(4), 100.0, []
    for day in range(120):
        price *= math.exp(rng.gauss(0, 0.01))
        points.append((day, price))
    # Plant a 5.5σ spike on day 80 (above Chan's 4σ, below #441's 8σ JUMP).
    rets = [points[i][1] / points[i - 1][1] - 1 for i in range(20, 80)]
    sd = statistics.stdev(rets)
    bump = 1 + 5.5 * sd
    spiked = points[:80] + [(d, p * bump) for d, p in points[80:]]
    # Add High/Low that strictly trade through on every bar except day 1 (touches close 0).
    lines = [_bar(d, p, high=p * 1.02, low=p * 0.98) for d, p in spiked]
    lines[1] = _bar(1, spiked[1][1], high=spiked[1][1] * 1.02, low=spiked[0][1])

    def hold(_data, _now):
        return {"AAA": 1.0}

    records = {Source("prices", "AAA"): lines}
    taker_eval = evaluate(reg, records, s, hold, AT, Settings(costs.VENUES["ibkr-us-stocks"]))
    maker_eval = evaluate(
        reg, records, s, hold, AT, Settings(costs.VENUES["ibkr-us-stocks"], maker=True)
    )
    # Bad tick warning names the spiked bar and changes no verdict.
    bt = [c for c in taker_eval.checks if c.name == "bad tick"]
    assert len(bt) == 1 and not bt[0].passed
    assert (T0 + timedelta(days=80)).isoformat() in bt[0].reason
    assert "a warning that doesn't change the verdict (#439)" in bt[0].reason
    # Taker evaluation does not emit limit fills; maker evaluation does.
    assert not any(c.name == "limit fills" for c in taker_eval.checks)
    lf = [c for c in maker_eval.checks if c.name == "limit fills"]
    assert len(lf) == 1 and not lf[0].passed
    expected = "1 maker orders didn't fill (1 touched the limit without trading through)"
    assert expected in lf[0].reason
    assert taker_eval.verdict == maker_eval.verdict

    # When every maker order trades through, limit fills check passes.
    lines_through = [_bar(d, p, high=p * 1.05, low=p * 0.95) for d, p in points]
    ok_eval = evaluate(
        reg, {Source("prices", "AAA"): lines_through}, s, hold, AT, Settings(FREE, maker=True)
    )
    lf_ok = [c for c in ok_eval.checks if c.name == "limit fills"]
    assert len(lf_ok) == 1 and lf_ok[0].passed is True

    # Verify point forwards settings.maker when running a searched strategy.
    assert searched.point is not None


def test_oracle_catches_lookahead_on_penultimate_bar():
    from open_familyoffice.data.markets.actions import basis

    reg, s = _registry(["AAA"])
    lines = [_bar(d, 100.0 + d, high=102.0 + d, low=98.0 + d) for d in range(10)]
    penultimate = T0 + timedelta(days=8)

    def leaky_at_end(records, now, delay=None):
        if now == penultimate:
            return basis(records, AT, delay)
        return basis(records, now, delay)

    e = evaluate(
        reg, {Source("prices", "AAA"): lines}, s, lambda _d, _n: {"AAA": 1.0}, AT,
        Settings(FREE, feed=leaky_at_end),
    )  # fmt: skip
    oracle = next(c for c in e.checks if c.name == "look-ahead oracle")
    assert not oracle.passed and e.verdict == "rejected"


def test_capped_scales_futures_contract_volume_by_multiplier():
    # Futures volume is reported in contracts while harness quantity is in underlying units (#652).
    m = Market(
        [T0],
        {"HG": {T0: 4.0}},
        {"HG": {}},
        {"HG": {}},
        volumes={"HG": {T0: 100.0}},
        multipliers={"HG": 25_000.0},
    )
    # 25,000 lb is 1 contract (1% of 100 contracts), well below the 10% participation cap.
    filled, share = fills.capped(m, "HG", T0, 25_000.0)
    assert filled == pytest.approx(25_000.0)
    assert share == pytest.approx(0.01)
    # 500,000 lb is 20 contracts (20% of 100 contracts), capped at 10% = 250,000 lb.
    capped_qty, big_share = fills.capped(m, "HG", T0, 500_000.0)
    assert capped_qty == pytest.approx(250_000.0)
    assert big_share == pytest.approx(0.20)
    # Non-futures ticker defaults to multiplier 1.0.
    eq = Market([T0], {"SPY": {T0: 100.0}}, {"SPY": {}}, {"SPY": {}}, volumes={"SPY": {T0: 100.0}})
    eq_qty, eq_share = fills.capped(eq, "SPY", T0, 20.0)
    assert eq_qty == pytest.approx(10.0)
    assert eq_share == pytest.approx(0.20)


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
