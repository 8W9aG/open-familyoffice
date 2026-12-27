"""Portfolios that mix betting, contract and price strategies, as sleeves (#1709)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest
from click.testing import CliRunner

from open_familyoffice import cli, mixed_portfolios, price_sleeves, units
from open_familyoffice.betting import betting, betting_portfolios
from open_familyoffice.costs import futures
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.costs import CHECKED, FX_VENUE, VENUES, CostModel
from open_familyoffice.costs.fills import payer
from open_familyoffice.costs.matching import Trade
from open_familyoffice.data.markets.actions import known_at
from open_familyoffice.evaluation.harness import (
    Market,
    Settings,
    benchmark_runs,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.evaluation.runs import Run
from open_familyoffice.fees import impact
from open_familyoffice.fees.duty import Duty
from open_familyoffice.price_sleeves import PriceSleeve, moving_cost
from open_familyoffice.storage.bar_keys import DailyBars
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker
from tests.test_betting_portfolios import _back_home, _matches, _rep
from tests.test_harness import AT, FLAT, FREE
from tests.test_portfolios import TARGETS, _world

NOW = datetime(2026, 1, 10, tzinfo=UTC)
CAPITAL = 100_000.0
# A fee of 1 a unit, so a fill's cost shows its quantity.
UNIT = CostModel("unit", lambda _p, q, _m: q, "https://example.org/", "2026-01-01", CHECKED)


def _at(day: int, hour: int = 0) -> datetime:
    """Day ``day`` after Monday 2025-01-06, at ``hour`` UTC."""
    return datetime(2025, 1, 6, hour, tzinfo=UTC) + timedelta(days=day)


def _sleeve(closes: list[float], held: list[dict[str, float]], *, ticker="SPY", model=FLAT,
            spread=0.0, returns=None, hold=None, start=0, **market) -> PriceSleeve:  # fmt: skip
    """A price sleeve over days ``start``, ``start + 1``, ... at 21:00, with its run's weights."""
    times = [_at(start + k, 21) for k in range(len(closes))]
    m = Market(times, {ticker: dict(zip(times, closes, strict=True))}, {ticker: {}},
               {ticker: {"2025-01": spread}}, **market)  # fmt: skip
    ends = tuple(t.isoformat() for t in times[1:])
    rets = tuple(returns or [0.0] * len(ends))
    run = Run(ends, rets, 0.0, 0.0, (), False, tuple(held))
    gross = tuple(sum(abs(w) for w in h.values()) for h in held)
    return PriceSleeve(ends, rets, (), gross, True, run, m, model, CAPITAL, hold or run)


# The venue of a fill


def test_a_fill_pays_its_ticker_s_venue_a_pair_s_fx_venue_or_the_run_s():
    times = [_at(0)]
    m = Market(times, {}, {}, {}, fees={"BTC": "kalshi"}, carry={"EURUSD": {}})
    assert payer(m, "BTC", FLAT) is VENUES["kalshi"]
    assert payer(m, "EURUSD", FLAT) is VENUES[FX_VENUE]
    assert payer(m, "SPY", FLAT) is FLAT


# The cost of moving money in or out of a price sleeve


def test_a_move_pays_one_fill_of_each_held_ticker_at_its_period_s_start():
    s = _sleeve([100.0, 50.0, 25.0, 40.0], [{"SPY": 1.0}, {"SPY": -0.5}, {}], model=UNIT)
    # The period that ends on day 1 starts on day 0, at 100: 0.5 × 100,000 / 100 units.
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(500 / CAPITAL)
    # A time between two of its ends is in the later period, which starts on day 1, at 50.
    # A short weight trades its size: 0.2 × 100,000 × 0.5 / 50 units.
    assert moving_cost(s, _at(2, 3).isoformat(), 0.2) == pytest.approx(200 / CAPITAL)
    assert moving_cost(s, _at(3, 21).isoformat(), 0.5) == 0.0  # it holds nothing then


def test_a_move_pays_the_stamp_duty_of_a_sale_on_its_day():
    duties = (Duty(date(2020, 1, 1), 0.0, 0.002, ""), Duty(date(2025, 1, 8), 0.0, 0.001, ""))
    s = _sleeve([100.0, 50.0, 25.0], [{"SPY": 1.0}, {"SPY": 0.5}],
                model=replace(FREE, duties=duties))  # fmt: skip
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(0.5 * 0.002)
    assert moving_cost(s, _at(2, 21).isoformat(), 0.5) == pytest.approx(0.5 * 0.5 * 0.001)


def test_a_move_costs_nothing_while_the_sleeve_is_cash_or_when_nothing_moves():
    s = _sleeve([100.0, 50.0, 25.0], [{"SPY": 1.0}, {"SPY": 1.0}])
    assert moving_cost(s, _at(1, 20).isoformat(), 0.5) == 0.0  # before its first end
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(10 / CAPITAL)
    assert moving_cost(s, _at(2, 21).isoformat(), 0.5) == pytest.approx(10 / CAPITAL)
    assert moving_cost(s, _at(2, 22).isoformat(), 0.5) == 0.0  # after its last end
    assert moving_cost(s, _at(1, 21).isoformat(), 0.0) == 0.0  # no quantity, no fill
    empty = _sleeve([100.0], [])
    assert moving_cost(empty, _at(0).isoformat(), 0.5) == 0.0
    # A zero-weight ticker is skipped without stopping later tickers in the same book.
    two = _sleeve([100.0, 50.0], [{"ZERO": 0.0, "SPY": 1.0}], model=UNIT)
    closes = {**two.market.closes, "ZERO": two.market.closes["SPY"]}
    two = replace(two, market=replace(two.market, closes=closes))
    assert moving_cost(two, _at(1, 21).isoformat(), 0.5) == pytest.approx(500 / CAPITAL)


def test_a_move_pays_the_quote_of_the_bar_that_it_fills_at():
    free = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)
    s = _sleeve([100.0, 50.0], [{"SPY": 1.0}], model=free, spread=0.01,
                bar_spreads={"SPY": {_at(0, 21): 0.002}})  # fmt: skip
    # Half of 0.2% on half of the capital, not half of the month's 1% (#3296).
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(0.0005)


def test_a_move_skips_a_close_at_or_below_0_and_pays_the_spread_and_the_multiplier():
    s = _sleeve([0.0, 50.0], [{"ES": 1.0}], ticker="ES", model=UNIT, multipliers={"ES": 50.0})
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == 0.0
    # 0.5 × 100,000 / 100 = 500 points, which are 10 contracts of 50.
    s = _sleeve([100.0, 50.0], [{"ES": 1.0}], ticker="ES", model=UNIT, multipliers={"ES": 50.0})
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(10 / CAPITAL)
    # Half of a 0.1% spread on the 50,000 moved, and the flat fee of 10.
    s = _sleeve([100.0, 50.0], [{"SPY": 1.0}], spread=0.001)
    want = futures.fill(FLAT, 100.0, 500.0, 0.1, 1.0) / CAPITAL
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(want)
    assert want == pytest.approx((10 + 25) / CAPITAL)
    # A ticker with its own venue pays that venue's fee, not the run's.
    s = _sleeve([100.0, 50.0], [{"SPY": 1.0}], model=UNIT, fees={"SPY": FX_VENUE})
    want = futures.fill(VENUES[FX_VENUE], 100.0, 500.0, 0.0, 1.0) / CAPITAL
    assert moving_cost(s, _at(1, 21).isoformat(), 0.5) == pytest.approx(want)
    assert want != pytest.approx(500 / CAPITAL)


def test_a_move_pays_the_impact_of_the_days_order_after_the_runs_own_fills():
    closes = [100.0, 101.0, 100.0, 102.0, 101.0]
    times = [_at(k, 21) for k in range(len(closes))]
    volumes = {"SPY": dict.fromkeys(times, 1e6)}
    s = _sleeve(closes, [{"SPY": 1.0}] * 4, model=FREE, volumes=volumes)
    start, at = s.market.times[3], _at(4, 21).isoformat()
    model = impact.Impact(s.market, y=1.0)
    model.add("SPY", start.date(), 300.0)  # the run's own fills that day
    s = replace(s, impact=model)
    quantity = 0.5 * CAPITAL / 102.0
    want = model.quote("SPY", start, quantity)
    assert want and want > impact.Impact(s.market, y=1.0).quote("SPY", start, quantity)
    assert moving_cost(s, at, 0.5) == pytest.approx(quantity * 102.0 * want / CAPITAL)
    assert moving_cost(s, at, 0.5) == moving_cost(s, at, 0.5)  # a move isn't added
    assert model.ordered == {("SPY", start.date()): 300.0}
    assert moving_cost(replace(s, impact=None), at, 0.5) == 0.0  # FREE, with no impact
    dry = replace(s, impact=impact.Impact(replace(s.market, volumes={}), y=1.0))
    assert moving_cost(dry, at, 0.5) == 0.0  # no volume, no impact


def test_ordered_puts_each_of_a_runs_fills_in_its_days_order():
    times = [_at(k, 21) for k in range(3)]
    m = Market(times, {"ES": dict.fromkeys(times, 100.0)}, {}, {}, multipliers={"ES": 50.0})
    day0, day1 = times[0].date(), times[1].date()
    trades = (Trade("ES", day0, 100.0, 100.0), Trade("ES", day0, -50.0, 100.0),
              Trade("ES", day1, 25.0, 100.0))  # fmt: skip
    run = Run(tuple(t.isoformat() for t in times[1:]), (0.0, 0.0), 0.0, 0.0, trades, True)
    got = price_sleeves.ordered(run, m)
    assert got.ordered == {("ES", day0): 3.0, ("ES", day1): 0.5}
    assert got.y == impact.Y and got.m is m


def test_charges_make_a_price_sleeve_pay_and_a_betting_sleeve_move_free():
    s = _sleeve([100.0, 50.0], [{"SPY": 1.0}])
    times = [_at(1, 21).isoformat()]
    charge = betting_portfolios.charges({"a": _rep(times, [0.0]), "b": s}, times)
    assert charge("a", 0, 0.5) == 0.0
    assert charge("b", 0, 0.5) == pytest.approx(10 / CAPITAL)


# The rebalance


def _two(weighting=None, window=None) -> Portfolio:
    holdings = (Holding("a", None), Holding("b", None))
    return Portfolio("p", "P", "D", "prelive", holdings, weighting=weighting, window=window)


def test_combine_charges_each_rebalance_but_the_first_and_the_weights_split_what_is_left():
    times = [_at(k).isoformat() for k in range(3)]
    members = {"a": ([0.5, 0.0, 0.0], [0.0] * 3, [0.0] * 3),
               "b": ([0.0, 0.0, 0.0], [0.0] * 3, [1.0] * 3)}  # fmt: skip
    asked = []

    def charge(sid, k, moved):
        asked.append((sid, k, round(moved, 9)))
        return 0.01 if sid == "b" else 0.0

    returns, exposures, path = betting_portfolios.combine(_two(), times, "daily", members, charge)
    # Day 0 is free. Day 1: a 0.75 and b 0.5 move to 0.625 each, and b pays 0.01.
    assert asked == [("a", 1, 0.125), ("b", 1, 0.125), ("a", 2, 0.0), ("b", 2, 0.0)]
    assert returns == pytest.approx([0.25, -0.01 / 1.25, -0.01 / 1.24])
    for k in range(3):  # the weights after the costs sum to 1 at each rebalance
        assert path["a"][k] == path["b"][k] == pytest.approx(0.5)
    assert exposures == pytest.approx([0.5, 0.5, 0.5])


def test_combine_ends_the_bankroll_when_a_rebalance_s_costs_take_all_of_it():
    times = [_at(k).isoformat() for k in range(3)]
    members = {"a": ([1.0, 0.0, 0.0], [0.0] * 3, [0.0] * 3),
               "b": ([0.0, 0.0, 0.0], [0.0] * 3, [0.0] * 3)}  # fmt: skip
    returns, exposures, path = betting_portfolios.combine(_two(), times, "daily", members,
                                                          lambda *_a: 5.0)  # fmt: skip
    assert returns == [0.5, -1.0, 0.0]  # -100% on day 1, then nothing is left
    assert exposures == [0.0, 0.0, 0.0] and path["a"] == [0.5, 0.0, 0.0]


def test_a_rebalance_reads_only_the_returns_before_it():
    times = [_at(k).isoformat() for k in range(5)]
    swing = [0.1, -0.1, 0.1, -0.1, 9.0]  # the swing at the last rebalance's own date
    members = {"a": ([0.0] * 5, [0.0, 0.01, -0.01, 0.01, 0.0], [0.0] * 5),
               "b": ([0.0] * 5, swing, [0.0] * 5)}  # fmt: skip
    folio = _two("inverse_volatility", 3)
    _r, _e, path = betting_portfolios.combine(folio, times, "daily", members)
    calm = {"a": members["a"][1], "b": [*swing[:4], -0.1]}
    moved = {s: (m[0], calm[s], m[2]) for s, m in members.items()}
    _r, _e, same = betting_portfolios.combine(folio, times, "daily", moved)
    assert path == same


# A football sleeve beside a SPY sleeve


def test_a_football_and_a_spy_sleeve_share_one_calendar_by_the_rules():
    football = _rep([_at(0).isoformat(), _at(2).isoformat()], [0.1, -0.05], bets=2)
    spy = _sleeve(
        [100.0, 102.0, 103.02, 99.9294], [{}, {}, {}], returns=[0.02, 0.01, -0.03], start=-1
    )
    ev = betting_portfolios.evaluate(_two(), {"a": football, "b": spy}, "daily", NOW)
    # A price sleeve holds, so the book is judged on its exposure, not its bets (#3123).
    position = next(c for c in ev.checks if c.name == "position")
    assert position.reason.startswith("its mean gross exposure is")
    times = [t for t, _r, _b in ev.series]
    # The union of their times: matches at midnight and SPY's closes at 21:00.
    assert times == [_at(0).isoformat(), _at(0, 21).isoformat(), _at(1, 21).isoformat(),
                     _at(2).isoformat(), _at(2, 21).isoformat()]  # fmt: skip
    # Football is cash between its matches, and its next return holds the gap.
    assert ev.members["a"] == (0.1, 0.0, 0.0, -0.05, 0.0)
    # SPY's returns are its own run's on its times, and 0 between them.
    assert ev.members["b"] == (0.0, 0.02, 0.01, 0.0, -0.03)
    # Equal weights, set again on each new day (day 0, day 1 and day 2), by hand.
    v = {"a": 0.5 * 1.1, "b": 0.5}
    want = [0.05]
    total = 1.05
    v["b"] *= 1.02
    want.append(sum(v.values()) / total - 1)
    total = sum(v.values())
    v = {"a": total / 2, "b": total / 2 * 1.01}
    want.append(sum(v.values()) / total - 1)
    total = sum(v.values())
    v = {"a": total / 2 * 0.95, "b": total / 2}
    want.append(sum(v.values()) / total - 1)
    total = sum(v.values())
    v["b"] *= 0.97
    want.append(sum(v.values()) / total - 1)
    assert [r for _t, r, _b in ev.series] == pytest.approx(want)
    assert ev.metrics["bets"].value == 2.0  # SPY's fills aren't bets
    assert ev.metrics["trades"].value == 0.0
    assert ev.weights["a"] + ev.weights["b"] == pytest.approx(1.0)


def test_a_rebalance_into_spy_pays_spy_s_costs_in_the_portfolio():
    football = _rep([_at(0).isoformat(), _at(1).isoformat(), _at(2).isoformat()],
                    [0.5, 0.0, 0.0])  # fmt: skip
    held = [{"SPY": 1.0}] * 4  # SPY's periods end on days 0 to 3 at 21:00
    free = _sleeve([100.0] * 5, held, model=FREE, start=-1)
    flat = _sleeve([100.0] * 5, held, start=-1)
    paid = betting_portfolios.evaluate(_two(), {"a": football, "b": flat}, "daily", NOW)
    gratis = betting_portfolios.evaluate(_two(), {"a": football, "b": free}, "daily", NOW)
    assert paid.series[2][0] == _at(1).isoformat()
    # Day 1's rebalance moves 0.125 out of football and into SPY: one flat fee of 10.
    (_t, r_paid, _b), (_u, r_free, _c) = paid.series[2], gratis.series[2]
    assert r_paid == pytest.approx(r_free - 10 / CAPITAL / 1.25)
    assert [r for _t, r, _b in paid.series[:2]] == [r for _t, r, _b in gratis.series[:2]]


def test_reports_add_each_betting_sleeve_s_checks_and_each_price_sleeve_s_buy_and_hold():
    football = betting.Replay(
        (_at(0).isoformat(), _at(1).isoformat()), (0.1, -0.1), (), (0, 0), (0.1, 0.1), 0.0, 2,
        2.0, (0.9, -1.0), (), (), (), (), (0.02, 0.04), (-0.05, -0.05), (0.04, 0.06),
        (0.1, -1.0), True,
    )  # fmt: skip
    hold = Run(("x", "y", "z"), (0.1, -0.5, 0.2), 0.0, 0.0, (), False, bills=(0.0, 0.0, 0.0))
    trade = Run((), (), 0.0, 0.0, ("fill", "fill"), False)  # type: ignore[arg-type]
    spy = _sleeve([100.0, 100.0], [{}], hold=hold)
    spy = PriceSleeve(spy.times, spy.returns, (), spy.exposures, True, trade, spy.market,
                      FLAT, CAPITAL, hold)  # fmt: skip
    metrics, checks = betting_portfolios.reports({"a": football, "b": spy})
    assert metrics["clv a"].value == pytest.approx(0.03)
    assert metrics["bets a"].value == 2.0 and metrics["mean margin a"].value == pytest.approx(0.05)
    assert [c.name for c in checks] == ["closing line value a", "betting benchmarks a"]
    assert metrics["buy and hold return b"].value == pytest.approx(1.1 * 0.5 * 1.2 - 1)
    assert "buy and hold sharpe over cash b" in metrics
    assert metrics["trades"].value == 2.0
    only, said = betting_portfolios.reports({"a": football})
    assert "trades" not in only and len(said) == 2


# A price strategy's run alone


def test_a_sleeve_is_the_strategy_s_own_run_on_its_backtest_s_market():
    reg, _p, records = _world()
    a = reg.strategies["a"]
    settings = Settings(FLAT, capital=CAPITAL)
    s = price_sleeves.sleeve(reg, records, a, TARGETS["a"], AT, settings)
    m = strategy_market(reg, records, a, AT, settings)
    alone = simulate(m, strategy_policy(reg, a, records, TARGETS["a"]), FLAT, CAPITAL, a.horizon)
    assert s.returns == alone.returns and s.times == alone.times and s.bills == alone.bills
    assert s.exposures == tuple(1.0 for _ in alone.held)  # always all in AAA
    assert s.hold.returns == benchmark_runs(m, a.tickers, FLAT, CAPITAL, a.horizon)[0].returns
    assert s.oracle_caught and s.model is FLAT and s.capital == CAPITAL and s.market == m
    assert price_sleeves.trades([s, s]) == 2 * len(alone.trades) > 0
    assert s.impact is not None and s.impact.y == impact.Y and s.impact.m == m
    first = alone.trades[0]
    assert s.impact.ordered[first.asset, first.day] == pytest.approx(abs(first.quantity))

    # A weekly sleeve acts once a week, as its own backtest does, not every day.
    weekly = replace(a, horizon="weekly")

    def flip(_data, now):
        return {"AAA": float(now.day % 2)}

    w = price_sleeves.sleeve(reg, records, weekly, flip, AT, settings)
    policy = strategy_policy(reg, weekly, records, flip)
    assert w.returns == simulate(m, policy, FLAT, CAPITAL, "weekly").returns
    assert w.returns != simulate(m, policy, FLAT, CAPITAL).returns

    def leaky(lines, _t, _delay):  # a bug that hands over every bar, the future too
        return [Bar(b.time.isoformat(), b.values) for b in known_at(lines, AT)]

    bad = price_sleeves.sleeve(reg, records, a, TARGETS["a"], AT, Settings(FLAT, feed=leaky))
    assert not bad.oracle_caught


# From the store, through the command


def _mixed_registry(*strategies: Strategy) -> Registry:
    url = "https://example.org/"
    data = {"football-data": Dataset("football-data", "F", "M", "f", url, "free", ("daily",),
                                     "free", "derived"),
            "prices": Dataset("prices", "P", "D", "p", url, "free", ("daily",), "free",
                              "derived")}  # fmt: skip
    tickers = {
        "E0": Ticker("E0", "E0", "sports betting", "f", True, "GBP",
                     (Source("football-data", "E0"),)),
        "SPY": Ticker("SPY", "SPY", "equities", "y", True, "USD", (Source("prices", "SPY"),)),
    }  # fmt: skip
    folio = Portfolio("p", "P", "D", "prelive",
                      tuple(Holding(s.id, None) for s in strategies))  # fmt: skip
    return Registry(data, tickers, {s.id: s for s in strategies}, {"p": folio})


def _mixed_store(root) -> Store:
    store = Store(root)
    price = 100.0
    for k in range(-30, 10):  # SPY each day at 21:00, known an hour later; the bill rate
        t = _at(k, 21)
        price *= 1.001 if k % 2 else 0.9995
        store.record(Source("prices", "SPY"), [Bar(t.isoformat(), {"Close": price})],
                     t + timedelta(hours=1))  # fmt: skip
        store.record(RISK_FREE, [Bar(_at(k).isoformat(), {"value": 4.0})], _at(k))
    return store


def _strategies():
    bet = Strategy("f", "F", "D.", "weekly", "prelive", ("E0",), (), {}, benchmark="cash")
    spy = Strategy("s", "S", "D.", "daily", "prelive", ("SPY",), ())
    return bet, spy


def test_evaluate_mixed_runs_each_kind_alone_and_keeps_the_holdings_order(tmp_path, monkeypatch):
    bet, spy = _strategies()
    reg = _mixed_registry(spy, bet)  # the price strategy first
    store = _mixed_store(tmp_path)
    monkeypatch.setattr(betting, "step_for", lambda s: _back_home)

    def load(_root, divisions, _when):
        return [m for m in _matches() if m.division in divisions]

    monkeypatch.setattr(betting, "load_matches", load)
    monkeypatch.setattr("open_familyoffice.strategies.implementation",
                        {"s": lambda _d, _n: {"SPY": 1.0}}.get)  # fmt: skip
    at = _at(12)
    ev = mixed_portfolios.evaluate_mixed(reg, reg.portfolios["p"], store, at, Settings(FREE))
    assert list(ev.members) == ["s", "f"]
    times = [t for t, _r, _b in ev.series]
    assert _at(0).isoformat() in times and _at(0, 21).isoformat() in times  # both calendars
    assert "clv f" not in ev.metrics and "bets f" in ev.metrics
    assert "buy and hold return s" in ev.metrics and ev.metrics["bets"].value == 6.0
    assert ev.verdict
    prices = mixed_portfolios.part(reg, reg.portfolios["p"], betting_portfolios.PRICES)
    assert [h.strategy for h in prices.holdings] == ["s"]


def test_price_runs_refuses_a_strategy_with_no_rule_and_no_code(tmp_path, monkeypatch):
    bet, spy = _strategies()
    reg = _mixed_registry(spy, bet)
    monkeypatch.setattr("open_familyoffice.strategies.implementation", {}.get)
    prices = mixed_portfolios.part(reg, reg.portfolios["p"], betting_portfolios.PRICES)
    with pytest.raises(ValueError, match="^no rule, and no code in strategies/, for s$"):
        mixed_portfolios.price_runs(reg, prices, Store(tmp_path), AT, Settings(FREE))
    both = _mixed_registry(replace(spy, id="t"), spy)
    with pytest.raises(ValueError, match="^no rule, and no code in strategies/, for s, t$"):
        mixed_portfolios.price_runs(both, both.portfolios["p"], Store(tmp_path), AT,
                                    Settings(FREE))  # fmt: skip


def _lines(*sources: Source) -> dict[Source, list[dict[str, float]]]:
    return {s: [{"value": 1.0}] for s in sources}


def test_absent_names_each_ticker_benchmark_and_dataset_with_no_lines():
    bet, spy = _strategies()
    reg = _mixed_registry(bet, spy)
    reg.tickers["REF"] = replace(reg.tickers["SPY"], id="REF", sources=(Source("prices", "REF"),))
    reg.tickers["IDX"] = replace(reg.tickers["SPY"], id="IDX", sources=(Source("prices", "IDX"),))
    rate = Source("fred", "FEDFUNDS")
    s = replace(spy, reads=("REF",), benchmark="IDX", datasets=(rate,))
    every = [Source("prices", t) for t in ("SPY", "REF", "IDX")] + [rate]
    assert mixed_portfolios.absent(reg, s, _lines(*every)) == []
    for gone in every:
        held = _lines(*every) | {gone: []}  # a series that was read and has no line
        assert mixed_portfolios.absent(reg, s, held) == [f"{gone.dataset}/{gone.symbol}"]
    assert mixed_portfolios.absent(reg, s, {}) == [f"{x.dataset}/{x.symbol}" for x in
                                                   sorted(every, key=every.index)]  # fmt: skip


def test_absent_reads_each_strategy_s_own_bars():
    _bet, spy = _strategies()
    reg = _mixed_registry(spy)
    hourly = Source("prices-hourly", "SPY")
    reg.tickers["SPY"] = replace(reg.tickers["SPY"], hourly=hourly)
    daily = Source("prices", "SPY")
    assert mixed_portfolios.absent(reg, spy, _lines(daily)) == []
    fast = replace(spy, horizon="hourly")
    assert mixed_portfolios.absent(reg, fast, _lines(daily)) == ["prices-hourly/SPY"]
    assert mixed_portfolios.absent(reg, fast, _lines(hourly)) == []
    # A mix keeps the daily bars of a series under their own key (#2614).
    mix = {daily: [], DailyBars("prices", "SPY"): [{"value": 1.0}]}
    assert mixed_portfolios.absent(reg, spy, mix) == []


def test_absent_judges_filings_by_group_and_every_other_series_alone(monkeypatch):
    _bet, spy = _strategies()
    reg = _mixed_registry(spy)
    price = Source("prices", "SPY")
    own = [Source("sec-xbrl", "1.assets"), Source("sec-xbrl", "2@2026-07-01...assets"),
           Source("sec-xbrl", "1.cogs"), Source("sec-text", "1.5"), Source("sec-text", "2"),
           Source("index-history", "sp100.A"), Source("index-history", "sp100.B")]  # fmt: skip
    monkeypatch.setattr(mixed_portfolios, "filed", lambda _r, _s: own)
    assert mixed_portfolios.absent(reg, spy, _lines(price)) == [
        "sec-xbrl/*.assets", "sec-xbrl/*.cogs", "sec-text/*", "index-history/sp100.A",
        "index-history/sp100.B"]  # fmt: skip
    # One firm's series is enough for its group, whether the first or the last has it.
    some = _lines(price, own[1], own[2], own[3], own[5])
    assert mixed_portfolios.absent(reg, spy, some) == ["index-history/sp100.B"]
    # A filing series that the strategy names in its datasets is judged alone.
    named = replace(spy, datasets=(own[3],))
    kept = _lines(price, *own) | {own[3]: []}
    assert mixed_portfolios.absent(reg, named, kept) == ["sec-text/1.5"]


def test_a_price_sleeve_with_a_missing_series_stops_the_run(tmp_path, monkeypatch):
    bet, spy = _strategies()
    gated = replace(spy, datasets=(Source("fred", "FEDFUNDS"), Source("fred", "DGS10")))
    also = replace(spy, id="t", datasets=(Source("fred", "FEDFUNDS"),))
    reg = _mixed_registry(gated, bet, also)
    store = _mixed_store(tmp_path)
    monkeypatch.setattr("open_familyoffice.strategies.implementation",
                        lambda _sid: lambda _d, _n: {"SPY": 1.0})  # fmt: skip
    prices = mixed_portfolios.part(reg, reg.portfolios["p"], betting_portfolios.PRICES)
    with pytest.raises(ValueError) as error:
        mixed_portfolios.price_runs(reg, prices, store, _at(12), Settings(FREE))
    assert str(error.value) == (
        f"the store {tmp_path} has no lines of a series: "
        "s reads fred/FEDFUNDS, fred/DGS10; t reads fred/FEDFUNDS"
    )


def test_the_command_evaluates_a_mixed_portfolio_and_records_it(tmp_path, monkeypatch):
    bet, spy = _strategies()
    reg = _mixed_registry(bet, spy)
    store = _mixed_store(tmp_path / "store")
    monkeypatch.setattr(units, "load", lambda *_a: reg)
    monkeypatch.setattr(betting, "step_for", lambda s: _back_home)
    monkeypatch.setattr(betting, "load_matches", lambda *_a: _matches())
    monkeypatch.setattr("open_familyoffice.strategies.implementation",
                        {"s": lambda _d, _n: {"SPY": 1.0}}.get)  # fmt: skip
    asked = []
    real = mixed_portfolios.evaluate_mixed

    def spy_on(registry, unit, st, at, settings):
        asked.append((settings.venue.venue, settings.regime))
        return real(registry, unit, st, _at(12), settings)

    monkeypatch.setattr(mixed_portfolios, "evaluate_mixed", spy_on)
    args = ["evaluate-portfolio", "p", "--store", str(tmp_path / "store"), "--venue", "ibkr-fx",
            "--regime", "us"]  # fmt: skip
    out = CliRunner().invoke(cli.main, args)
    assert out.exit_code == 0, out.output
    assert asked == [("ibkr-fx", "us")]
    assert out.output.startswith("p: ") and "pass  risk-free rate" in out.output
    assert len(store.evaluations("portfolios", "p")) == 1
    monkeypatch.setattr(betting, "step_for", lambda s: None)
    out = CliRunner().invoke(cli.main, args)
    assert out.exit_code == 1 and "Error: no betting step() in strategies/ for f" in out.output


def test_a_portfolio_of_price_strategies_only_is_still_one_simulate_run(tmp_path, monkeypatch):
    _bet, spy = _strategies()
    reg = _mixed_registry(spy)
    _mixed_store(tmp_path / "store")
    monkeypatch.setattr(units, "load", lambda *_a: reg)
    monkeypatch.setattr("open_familyoffice.strategies.implementation",
                        {"s": lambda _d, _n: {"SPY": 1.0}}.get)  # fmt: skip
    monkeypatch.setattr(mixed_portfolios, "evaluate_mixed", None)  # it must not be called
    out = CliRunner().invoke(cli.main, ["evaluate-portfolio", "p", "--store",
                                        str(tmp_path / "store")])  # fmt: skip
    assert out.exit_code == 0, out.output
    assert betting_portfolios.held_kind(reg, reg.portfolios["p"]) == betting_portfolios.PRICES
