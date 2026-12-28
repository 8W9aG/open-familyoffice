"""The evaluation harness (#87) and its benchmarks (#261).

Its evaluations also test `open_familyoffice.evaluation.harness_checks.with_checks`: the tax,
survivorship and venue checks that each record carries.
"""

# Reads data: open_familyoffice

import math
import random
import re
import statistics
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import pytest
from click.testing import CliRunner

from open_familyoffice import cli
from open_familyoffice.bootstrap_blocks import gap_test
from open_familyoffice.bootstrap_blocks.harness_gap import price_gap_test
from open_familyoffice.costs import dividend_tax, tax
from open_familyoffice.costs.costs import CHECKED, FX_VENUE, IBKR_FX_MINIMUM, VENUES, CostModel
from open_familyoffice.costs.dividend_tax import Dividend
from open_familyoffice.costs.fxcarry import resized
from open_familyoffice.costs.matching import Trade
from open_familyoffice.costs.tax import after_tax
from open_familyoffice.data.markets.actions import known_at
from open_familyoffice.evaluation import benchmarks, harness, verdict
from open_familyoffice.evaluation.harness import (
    CAPITAL,
    Market,
    Run,
    Settings,
    _excess,
    _period,
    benchmark_runs,
    buy_and_hold,
    evaluate,
    inverse_volatility,
    market,
    one_over_n,
    simulate,
)
from open_familyoffice.evaluation.harness_checks import _after_tax, _sharpe_gap, _versus
from open_familyoffice.evaluation.oracle import Oracle
from open_familyoffice.phases import strategy_phases
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.store.vintages import released
from open_familyoffice.strategies import StrategyError
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2020, 1, 1, 21, tzinfo=UTC)
AT = datetime(2022, 6, 1, tzinfo=UTC)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)
FLAT = CostModel("flat", lambda _p, _q, _m: 10.0, "https://example.org/", "2026-01-01", CHECKED)


def _line(day, values, seen=None):
    t = T0 + timedelta(days=day)
    return {"time": t.isoformat(), "seen_at": (seen or t + timedelta(hours=1)).isoformat(),
            "values": values}  # fmt: skip


def _walk(n, seed, vol=0.01, pattern=0.0, ranges=True):
    """A random-walk close, with an optional planted swing: up on even days, down on odd."""
    r, p, lines = random.Random(seed), 100.0, []
    for d in range(n):
        p *= math.exp(r.gauss(0, vol) + (pattern if d % 2 == 0 else -pattern))
        values = {"Close": p, "High": p * 1.005, "Low": p * 0.995} if ranges else {"Close": p}
        lines.append(_line(d, values))
    return lines


def _registry(tickers, survivorship="free", regulated=True):
    data = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",),
                   survivorship, "derived")  # fmt: skip
    units = {t: Ticker(t, t, "equities", "X", regulated, "USD", (Source("prices", t),))
             for t in tickers}  # fmt: skip
    s = Strategy("s", "S", "D", "daily", "prelive", tuple(tickers), ())
    return Registry({"prices": data}, units, {"s": s}, {}), s


def _hold(data, now):
    return {"AAA": 1.0}


# The market and one period


def test_market_keeps_the_shared_closes_on_the_end_basis():
    a = [_line(0, {"Close": 100.0}), _line(1, {"Close": 102.0}), _line(2, {"Close": 51.0,
         "Stock Splits": 2.0, "Dividends": 0.5})]  # fmt: skip
    b = [_line(1, {"Close": 10.0}), _line(2, {"Close": 11.0})]
    m = market({"A": a, "B": b}, AT)
    assert m.times == [T0, T0 + timedelta(days=1), T0 + timedelta(days=2)]  # every ticker's
    assert T0 not in m.closes["B"]  # B isn't listed yet on day 0 (#854)
    assert m.closes["A"][m.times[1]] == 51.0  # 102 before the 2-for-1 split
    assert _period(m, "A", *m.times[1:]) == pytest.approx((51.0 + 0.5) / 51.0 - 1)
    assert _period(m, "B", *m.times[1:]) == pytest.approx(0.1)
    assert m.spreads["A"] == {}  # no high or low, so no estimate


@pytest.mark.parametrize(("tickers", "message"), [
    ({}, "a run needs at least one ticker"),
    ({"A": [_line(0, {"Close": 1.0})]}, "1 time(s): a run needs at least 2"),
    ({"A": [_line(0, {"Close": 1.0}), _line(1, {"Close": 0.0})]},
     "1 time(s): a run needs at least 2"),
])  # fmt: skip
def test_market_refuses_what_it_cant_run(tickers, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        market(tickers, AT)


def test_a_period_counts_only_the_dividends_inside_it():
    lines = [_line(0, {"Close": 10.0, "Dividends": 9.0}), _line(1, {"Close": 10.0}),
             _line(2, {"Close": 10.0, "Dividends": 1.0})]  # fmt: skip
    m = market({"A": lines}, AT)
    assert _period(m, "A", m.times[0], m.times[1]) == 0.0
    assert _period(m, "A", m.times[1], m.times[2]) == pytest.approx(0.1)


# The loop, the drift and the costs


def _two():
    a = [_line(d, {"Close": c}) for d, c in enumerate([100.0, 110.0, 99.0])]
    b = [_line(d, {"Close": c}) for d, c in enumerate([50.0, 50.0, 60.0])]
    return market({"A": a, "B": b}, AT)


def test_buy_and_hold_buys_once_and_lets_the_weights_drift():
    run = simulate(_two(), buy_and_hold(["A", "B"]), FREE, 1000.0)
    # Period 1: A +10%, B 0%: (0.5·0.1) = 5%. Weights drift to 0.55/1.05 and 0.5/1.05.
    w_a = 0.55 / 1.05
    assert run.returns == pytest.approx((0.05, w_a * -0.1 + (1 - w_a) * 0.2))
    assert [t.asset for t in run.trades] == ["A", "B"]  # only the first buys
    assert run.trades[0] == Trade("A", (T0).date(), 5.0, 100.0, 0.0)
    assert run.turnover == pytest.approx(0.5) and run.costs == 0.0 and not run.short
    assert run.times == tuple(t.isoformat() for t in _two().times[1:])


def test_one_over_n_rebalances_each_period_and_pays_for_it():
    run = simulate(_two(), one_over_n(["A", "B"]), FLAT, 1000.0)
    assert len(run.trades) == 4  # two buys, then a sell and a buy back to 1/2 each
    first = (1000.0 - 20.0) * 1.05 / 1000.0 - 1
    assert run.returns[0] == pytest.approx(first)
    assert run.costs == 40.0
    assert run.turnover == pytest.approx((1.0 + 2 * abs(0.5 - 0.55 / 1.05)) / 2)


def test_a_short_target_marks_the_run_and_its_trade_is_a_sell():
    run = simulate(_two(), lambda _n, _w: {"A": -0.5}, FREE, 1000.0)
    assert run.short and run.trades[0].quantity == -5.0
    assert run.returns[0] == pytest.approx(-0.05)


def test_the_spread_estimate_is_charged_from_its_month():
    lines = _walk(70, seed=3)
    m = market({"AAA": lines}, AT)
    month = m.times[40].strftime("%Y-%m")
    estimate = m.spreads["AAA"][month]  # January's estimate, used in February
    run = simulate(m, lambda now, _w: {"AAA": 1.0} if now == m.times[40] else {}, FREE, 1e5)
    buy = run.trades[0]
    assert buy.costs == pytest.approx(buy.quantity * buy.price * estimate / 2)
    assert estimate > 0


# The oracle and the evaluation


def test_the_oracle_sees_nothing_after_now_from_a_sound_feed():
    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(60, seed=1)}
    e = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    assert e.checks[0].passed and e.checks[0].name == "look-ahead oracle"


def test_the_record_keeps_each_spell_in_the_market():
    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(60, seed=1)}
    e = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    assert e.trades == ((0, len(e.series) - 1),)  # always held: one spell over every row

    def weekly(data, _now):  # in for 3 bars of each 5, flat for the other 2
        return {"AAA": 1.0} if len(data.ticker("AAA")) % 5 < 3 else {}

    e = evaluate(reg, records, s, weekly, AT, Settings(FREE))
    assert len(e.trades) > 5
    assert all(last - first == 2 for first, last in e.trades[1:-1])
    assert all(b[0] - a[1] == 3 for a, b in pairwise(e.trades))  # two flat rows between
    # Each row's gross exposure, for the climb (#3483): 1 in a spell, 0 between them.
    assert len(e.exposures) == len(e.series)
    inside = {k for first, last in e.trades for k in range(first, last + 1)}
    assert all(x == pytest.approx(1.0 if k in inside else 0.0) for k, x in enumerate(e.exposures))


def test_spells_are_the_runs_of_periods_that_hold_a_position():
    assert harness.spells([]) == ()
    assert harness.spells([{}, {"A": 0.0}]) == ()  # a weight of 0 holds nothing
    assert harness.spells([{"A": 1.0}, {"A": 1.0}]) == ((0, 1),)
    assert harness.spells([{"A": 1.0}, {}, {"A": -0.5, "B": 0.5}]) == ((0, 0), (2, 2))
    assert harness.spells([{}, {"A": 0.1}, {"A": 0.2}, {}]) == ((1, 2),)


def test_a_leaky_feed_is_caught_and_rejected():
    reg, s = _registry(["AAA"])
    lines = _walk(60, seed=1)

    def leaky(records, _t, _delay):  # a bug that hands over every bar, the future too
        return [Bar(b.time.isoformat(), b.values) for b in known_at(records, AT)]

    e = evaluate(reg, {Source("prices", "AAA"): lines}, s, _hold, AT, Settings(FREE, feed=leaky))
    assert not e.checks[0].passed and e.verdict == "rejected"
    pool = next(c for c in e.checks if c.name == "pool candidate")
    assert not pool.passed and pool.reason == "planted look-ahead oracle was not caught"


def test_the_oracle_goes_long_when_it_sees_the_future():
    oracle = Oracle("AAA")
    reg, _ = _registry(["AAA"])
    from open_familyoffice.strategies import Data

    later = Bar((T0 + timedelta(days=5)).isoformat(), {"Close": 1.0})
    data = Data(reg, {Source("prices", "AAA"): [later]})
    assert Oracle("AAA").saw_future is False  # nothing seen before it runs
    assert oracle(data, T0) == {"AAA": 1.0} and oracle.saw_future
    assert Oracle("AAA")(Data(reg, {Source("prices", "AAA"): []}), T0) == {}


def test_holding_a_random_walk_is_no_better_than_buying_and_holding_it():
    reg, s = _registry(["AAA"])
    e = evaluate(reg, {Source("prices", "AAA"): _walk(400, seed=4)}, s, _hold, AT,
                 Settings(VENUES["ibkr-us-stocks"]))  # fmt: skip
    assert e.verdict != "paper trade"
    assert e.metrics["excess after tax"].value == pytest.approx(0.0, abs=1e-12)
    assert not e.checks[2].passed  # it is the benchmark, so StepM can't pick it
    checks = {c.name: c for c in e.checks}
    assert checks["tax"].reason == "after tax under uk, with open positions not sold at the end"
    assert checks["regulated venues"].reason == (
        "a warning that doesn't change the verdict (#231): every ticker trades on a regulated venue"
    )
    names = [c.name for c in e.checks]
    assert names[-7:] == ["tax", "survivorship", "regulated venues", "crisis windows",
                          "trading speed", "benchmark", "data quality"]  # fmt: skip
    assert e.trials == 1 and e.kind == "strategies" and e.unit == "s"


def test_a_planted_pattern_is_found():
    reg, s = _registry(["AAA"])
    lines = _walk(400, seed=2, vol=0.005, pattern=0.004)

    def swing(data, _now):  # long before an up day, short before a down day
        return {"AAA": 1.0 if len(data.ticker("AAA")) % 2 == 1 else -1.0}

    e = evaluate(reg, {Source("prices", "AAA"): lines}, s, swing, AT, Settings(FREE))
    assert e.verdict in ("candidate", "paper trade")
    assert e.metrics["dsr"].value > 0.95
    assert e.metrics["min track record"].value > 0  # its Sharpe ratio is positive
    tax = next(c for c in e.checks if c.name == "tax")
    assert not tax.passed  # the tax is out of scope
    assert tax.reason == (
        "it holds short positions, which the tax rules here don't cover: before tax"
    )
    assert next(c for c in e.checks if c.name == "borrow fee").passed is False
    assert next(c for c in e.checks if c.name == "position").passed  # it is always invested


def test_two_tickers_are_judged_against_both_benchmarks():
    reg, s = _registry(["AAA", "BBB"], survivorship="biased", regulated=False)
    records = {Source("prices", t): _walk(120, seed=i) for i, t in enumerate(["AAA", "BBB"])}
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 0.5, "BBB": 0.5}, AT, Settings(FREE))
    checks = {c.name: c for c in e.checks}
    survivorship, venues = checks["survivorship"], checks["regulated venues"]
    assert survivorship.passed and "names a fixed set of tickers" in survivorship.reason  # #1058
    assert not venues.passed and venues.reason == (
        "a warning that doesn't change the verdict (#231): AAA, BBB trade on unregulated venues"
    )


def test_a_family_of_trials_is_judged_together():
    reg, s = _registry(["AAA"])
    r = random.Random(9)
    others = [[r.gauss(0, 0.01) for _ in range(119)] for _ in range(3)]
    seen: list[tuple[str, ...]] = []

    def from_run(times: tuple[str, ...], rets: tuple[float, ...], bills: tuple[float, ...]):
        assert len(times) == len(rets) == 119 and bills == ()  # no bill rate in its records
        seen.append(times)
        return others, 0.0001

    e = evaluate(reg, {Source("prices", "AAA"): _walk(120, seed=5)}, s, _hold, AT,
                 Settings(FREE), family=from_run)  # fmt: skip
    assert e.trials == 4 and "pbo" in e.metrics and len(seen) == 1


def test_a_strategy_s_own_search_is_judged_over_the_run_s_bills(monkeypatch):
    from open_familyoffice.costs.cash import RISK_FREE

    reg, s = _registry(["AAA"])
    seen = []
    monkeypatch.setattr(strategy_phases, "searched", lambda *a: seen.append(a[-1]))  # no search
    bills = [_line(d, {"value": 4.0}) for d in range(120)]  # 4% a year, each day
    e = evaluate(reg, {Source("prices", "AAA"): _walk(120, seed=5), RISK_FREE: bills}, s, _hold,
                 AT, Settings(FREE))  # fmt: skip
    assert seen == [e.bills] and any(b > 0 for b in e.bills)


def test_a_ticker_s_hourly_source_in_the_records_is_its_bars():
    reg, s = _registry(["AAA"])
    hourly = Source("prices", "AAA-hourly")
    reg.tickers["AAA"] = replace(reg.tickers["AAA"], hourly=hourly)
    e = evaluate(reg, {hourly: _walk(60, seed=3)}, s, _hold, AT, Settings(FREE))
    assert len(e.series) == 59  # read from the hourly source, which the records hold


def test_a_falling_strategy_has_no_min_track_record():
    reg, s = _registry(["AAA"])
    lines = [_line(d, {"Close": 100.0 - d}) for d in range(30)]
    e = evaluate(reg, {Source("prices", "AAA"): lines}, s, _hold, AT, Settings(FREE))
    assert "min track record" not in e.metrics


def test_a_strategy_that_breaks_the_rules_stops_the_run():
    reg, s = _registry(["AAA"])
    with pytest.raises(StrategyError):
        evaluate(reg, {Source("prices", "AAA"): _walk(10, seed=1)}, s,
                 lambda _d, _n: {"AAA": 2.0}, AT, Settings(FREE))  # fmt: skip


# Tax and the excess


def test_the_excess_after_tax_charges_the_extra_tax_as_a_share_of_each_run_s_equity():
    day = date(2021, 5, 1)
    times = ("2021-05-02T00:00:00+00:00", "2021-06-02T00:00:00+00:00")  # one UK tax year
    run = Run(
        times,
        (0.02, 0.0),
        0.0,
        0.0,
        (Trade("A", day, 100, 100.0), Trade("A", date(2021, 6, 1), -100, 300.0)),
        False,
    )
    bench = Run(times, (0.0, 0.0), 0.0, 0.0, (), False)
    due = dividend_tax.total("uk", run.trades, ())
    taxed = Run(times, (0.0, 0.0), 0.0, 0.0, run.trades[:1] + (
        Trade("A", date(2021, 6, 1), -100, 200.0),), False)  # fmt: skip
    both = _excess(run, taxed, Settings(FREE, capital=10_000.0))
    # The run's equity is 10,200 when its year's tax is paid, and the other's is 10,000.
    expected = 0.01 - (due / 10_200.0 - dividend_tax.total("uk", taxed.trades, ()) / 10_000.0) / 2
    assert both == pytest.approx(expected)
    assert due > 0  # a gain of 20,000, above the UK's annual exempt amount
    excess = _excess(run, bench, Settings(FREE, capital=10_000.0))
    assert excess == pytest.approx(0.01 - due / 10_200.0 / 2)
    short = Run(times, (0.02, 0.0), 0.0, 0.0, (), True)
    assert _excess(short, bench, Settings(FREE)) == pytest.approx(0.01)
    with pytest.raises(ValueError, match="^the benchmark's times differ from the strategy's$"):
        _excess(run, Run(times[:1], (0.0,), 0.0, 0.0, (), False), Settings(FREE))


def test_a_benchmark_that_compounds_1000_fold_keeps_its_lead_after_tax():
    # The benchmark grows 10,000 to 10m over ten UK tax years, and sells at the end. Its tax,
    # in currency, is far above the starting capital. The strategy barely grows (#1170).
    times = tuple(f"{2011 + k}-05-01T00:00:00+00:00" for k in range(10))
    rate = 1000 ** (1 / 10) - 1
    bench = Run(times, (rate,) * 10, 0.0, 0.0, (
        Trade("A", date(2010, 5, 1), 100, 100.0),
        Trade("A", date(2019, 5, 1), -100, 100_000.0)), False)  # fmt: skip
    run = Run(times, (0.0001,) * 10, 0.0, 0.0, (
        Trade("B", date(2010, 5, 1), 100, 100.0),
        Trade("B", date(2019, 5, 1), -100, 101.0)), False)  # fmt: skip
    settings = Settings(FREE, capital=10_000.0)
    due = dividend_tax.total("uk", bench.trades, ())
    assert due > 100 * settings.capital
    excess = _excess(run, bench, settings)
    gap = 0.0001 - rate
    # The benchmark's tax is a share of its 10m when paid, not of the 10,000 it started with.
    assert excess == pytest.approx(gap + due / (settings.capital * (1 + rate) ** 9) / 10)
    assert excess < 0
    assert gap + due / settings.capital / 10 > 0  # the old rule's sign, which #1170 fixed


def test_each_tax_year_is_charged_at_its_last_period_s_equity():
    # UK years start on 6 April. The trades' years are 2020/21 and 2021/22, and the second
    # year's last period is the run's last.
    times = ("2020-05-01", "2021-01-01", "2021-05-01", "2021-07-01")
    returns = (0.5, 1.0, -0.5, 0.25)
    trades = (
        Trade("A", date(2020, 5, 1), 100, 100.0),
        Trade("A", date(2020, 6, 1), -100, 500.0),
        Trade("B", date(2021, 5, 1), 100, 100.0),
        Trade("B", date(2021, 6, 1), -100, 600.0),
    )
    run = Run(times, returns, 0.0, 0.0, trades, False)
    flat = Run(times, (0.0,) * 4, 0.0, 0.0, (), False)
    yearly = tax.yearly_tax("uk", trades)
    first, second = yearly[date(2020, 4, 6)], yearly[date(2021, 4, 6)]
    assert first > 0 and second > 0
    # Equity: 15,000, then 30,000 at the end of 2020/21's last period; 15,000, then 18,750.
    drag = first / 30_000.0 + second / 18_750.0
    assert _excess(run, flat, Settings(FREE, capital=10_000.0)) == pytest.approx(
        statistics.fmean(returns) - drag / 4
    )


def test_from_a_first_period_only_the_later_periods_and_their_tax_years_count():
    # The same run as above, judged from its third period (#2744). The 2020/21 tax goes to
    # the second period, so it drops out. The 2021/22 tax stays.
    times = ("2020-05-01", "2021-01-01", "2021-05-01", "2021-07-01")
    returns = (0.5, 1.0, -0.5, 0.25)
    trades = (
        Trade("A", date(2020, 5, 1), 100, 100.0),
        Trade("A", date(2020, 6, 1), -100, 500.0),
        Trade("B", date(2021, 5, 1), 100, 100.0),
        Trade("B", date(2021, 6, 1), -100, 600.0),
    )
    run = Run(times, returns, 0.0, 0.0, trades, False)
    flat = Run(times, (0.0,) * 4, 0.0, 0.0, (), False)
    second = tax.yearly_tax("uk", trades)[date(2021, 4, 6)]
    assert _excess(run, flat, Settings(FREE, capital=10_000.0), 2) == pytest.approx(
        statistics.fmean(returns[2:]) - second / 18_750.0 / 2
    )
    short = Run(times, returns, 0.0, 0.0, (), True)
    assert _excess(short, flat, Settings(FREE), 3) == pytest.approx(0.25)


def test_the_sharpe_gap_takes_each_tax_off_the_period_that_pays_it():
    # #2948: the check reads the Sharpe ratio over the bills, after costs and tax. The same
    # run as above: its 2020/21 tax comes off the second period, its 2021/22 tax the fourth.
    times = ("2020-05-01", "2021-01-01", "2021-05-01", "2021-07-01")
    returns = (0.5, 1.0, -0.5, 0.25)
    trades = (
        Trade("A", date(2020, 5, 1), 100, 100.0),
        Trade("A", date(2020, 6, 1), -100, 500.0),
        Trade("B", date(2021, 5, 1), 100, 100.0),
        Trade("B", date(2021, 6, 1), -100, 600.0),
    )
    bills = (0.01, 0.02, 0.01, 0.02)
    run = Run(times, returns, 0.0, 0.0, trades, False, bills=bills)
    cash = Run(times, bills, 0.0, 0.0, (), False, bills=bills)  # its excess never varies
    yearly = tax.yearly_tax("uk", trades)
    first, second = yearly[date(2020, 4, 6)], yearly[date(2021, 4, 6)]
    taxes = (0.0, first / 30_000.0, 0.0, second / 18_750.0)
    over = [r - t - b for r, t, b in zip(returns, taxes, bills, strict=True)]
    settings = Settings(FREE, capital=10_000.0)
    expected = statistics.fmean(over) / statistics.stdev(over)
    assert _sharpe_gap(run, cash, settings) == pytest.approx(expected)
    assert _sharpe_gap(cash, run, settings) == pytest.approx(-expected)
    late = over[2:]
    assert _sharpe_gap(run, cash, settings, 2) == pytest.approx(
        statistics.fmean(late) / statistics.stdev(late)
    )
    # A short run's tax is out of scope, for it and for its benchmark, as in _excess.
    short = Run(times, returns, 0.0, 0.0, trades, True, bills=bills)
    raw = [r - b for r, b in zip(returns, bills, strict=True)]
    assert _sharpe_gap(short, cash, settings) == pytest.approx(
        statistics.fmean(raw) / statistics.stdev(raw)
    )
    with pytest.raises(ValueError, match="^the benchmark's times differ from the strategy's$"):
        _sharpe_gap(run, Run(times[:1], (0.0,), 0.0, 0.0, (), False), settings)


def test_a_levered_run_and_its_unlevered_twin_have_the_same_sharpe_gap():
    # #2948: twice the excess over the bills doubles the mean excess, not the Sharpe ratio.
    times = tuple(f"2021-0{m}-01" for m in range(1, 7))
    bills = (0.001,) * 6
    excess = (0.01, -0.005, 0.02, 0.0, -0.01, 0.015)
    rule = Run(times, tuple(b + e for b, e in zip(bills, excess, strict=True)), 0.0, 0.0, (),
               True, bills=bills)  # fmt: skip
    twin = replace(rule, returns=tuple(b + 2 * e for b, e in zip(bills, excess, strict=True)))
    moves = (0.03, -0.02, 0.04, 0.01, -0.02, 0.0)
    bench = replace(rule, returns=tuple(b + e for b, e in zip(bills, moves, strict=True)))
    settings = Settings(FREE)
    assert _excess(twin, bench, settings) > 0 > _excess(rule, bench, settings)
    assert _sharpe_gap(twin, bench, settings) == pytest.approx(_sharpe_gap(rule, bench, settings))


def test_versus_takes_the_smallest_mean_and_sharpe_gap_each_on_its_own():
    # One benchmark has the higher mean, the other the higher Sharpe ratio (#2948).
    times = tuple(f"2021-0{m}-01" for m in range(1, 5))
    bills = (0.0,) * 4
    run = Run(times, (0.02, -0.01, 0.03, 0.0), 0.0, 0.0, (), True, bills=bills)
    loud = replace(run, returns=(0.08, -0.06, 0.09, -0.03))  # mean 0.02, Sharpe 0.24
    calm = replace(run, returns=(0.006, 0.004, 0.007, 0.003))  # mean 0.005, Sharpe 2.7
    settings = Settings(FREE)
    assert _versus(run, [loud, calm], settings) == (
        pytest.approx(_excess(run, loud, settings)),
        pytest.approx(_sharpe_gap(run, calm, settings)),
    )
    assert _versus(run, [calm], settings, 2) == (
        pytest.approx(_excess(run, calm, settings, 2)),
        pytest.approx(_sharpe_gap(run, calm, settings, 2)),
    )


def test_the_price_gap_test_reads_the_hardest_benchmark_after_tax_from_first():
    # #3583: each benchmark is tested on monthly returns, and the largest p-value counts.
    rng = random.Random(8)
    times = tuple((date(2020, 1, 1) + timedelta(days=k)).isoformat() for k in range(730))
    bills = (0.0001,) * 730
    moves = [rng.gauss(0.0003, 0.01) for _ in times]
    run = Run(times, tuple(0.5 * m + rng.gauss(0.001, 0.004) for m in moves), 0.0, 0.0, (),
              True, bills=bills)  # fmt: skip
    weak = replace(run, returns=tuple(moves))
    strong = replace(run, returns=tuple(r + rng.gauss(0.0005, 0.002) for r in run.returns))
    settings = Settings(FREE, seed=3)
    tests = [gap_test.against(list(times[30:]), _after_tax(run, settings, True)[30:],
                              _after_tax(b, settings, True)[30:], list(bills[30:]), 3)
             for b in (weak, strong)]  # fmt: skip
    assert tests[1].p_value > tests[0].p_value
    assert price_gap_test(run, [weak, strong], settings, 30) == tests[1]
    assert price_gap_test(run, [weak], settings, 30) == tests[0]
    with pytest.raises(ValueError, match="^the benchmark's times differ from the strategy's$"):
        price_gap_test(run, [weak, replace(strong, times=times[:1])], settings)
    # strategy_phases._case passes the post-build offset k into price_gap_test (#3583).
    sim = strategy_phases.Simulated(
        kind="strategies",
        unit="edge-s",
        at=T0.isoformat(),
        run=run,
        benchmarks=(weak,),
        oracle_ok=True,
        survivor=None,
    )
    from types import SimpleNamespace

    strat = Strategy(
        "edge-s",
        "Edge",
        "long",
        "daily",
        "candidate",
        (),
        (),
        source=SimpleNamespace(split=(date(2020, 7, 1),)),  # type: ignore[arg-type]
        edges=("all",),  # type: ignore[arg-type]
    )
    case, _ = strategy_phases._case(sim, strat, T0, settings, None)
    k = times.index("2020-07-02")
    assert case.gap_test == price_gap_test(run, [weak], settings, k)
    assert case.gap_test != price_gap_test(run, [weak], settings, 0)


def test_a_tax_year_that_ends_before_the_first_period_is_charged_at_the_first():
    # The trades fall in 2020/21, which ends before the first period does.
    times = ("2021-05-01", "2021-06-01")
    trades = (Trade("A", date(2021, 1, 1), 100, 100.0), Trade("A", date(2021, 2, 1), -100, 500.0))
    run = Run(times, (1.0, 0.5), 0.0, 0.0, trades, False)
    flat = Run(times, (0.0, 0.0), 0.0, 0.0, (), False)
    due = dividend_tax.total("uk", trades, ())
    assert _excess(run, flat, Settings(FREE, capital=10_000.0)) == pytest.approx(
        0.75 - due / 20_000.0 / 2
    )


def test_a_ruined_run_pays_no_tax_from_the_equity_it_lost():
    times = ("2021-05-01", "2021-06-01")
    trades = (Trade("A", date(2021, 4, 10), 100, 100.0), Trade("A", date(2021, 4, 20), -100, 500.0))
    ruined = Run(times, (-1.0, 0.0), 0.0, 0.0, trades, False)
    flat = Run(times, (0.0, 0.0), 0.0, 0.0, (), False)
    assert dividend_tax.total("uk", trades, ()) > 0
    assert _excess(ruined, flat, Settings(FREE)) == pytest.approx(-0.5)
    # Any equity above 0 pays, however small. A tax over the equity left takes all of it,
    # so the paying period's return after tax is -1 (#2810).
    small = Run(times, (-0.5, 0.0), 0.0, 0.0, trades, False)
    due = dividend_tax.total("uk", trades, ())
    assert due > 0.5  # more than the equity left
    assert _excess(small, flat, Settings(FREE, capital=1.0)) == pytest.approx(-0.25 - 1.0 / 2)
    # With enough capital, the tax is a share of the equity left, as before.
    rich = Settings(FREE, capital=1e9)
    assert _excess(small, flat, rich) == pytest.approx(-0.25 - due / 0.5e9 / 2)


def test_the_tax_by_year_sums_to_the_total_and_adds_each_year_s_dividends():
    trades = (Trade("A", date(2020, 5, 1), 100, 100.0), Trade("A", date(2020, 6, 1), -100, 500.0))
    paid = [Dividend("A", date(2020, 7, 1), 1_000.0, ""),
            Dividend("A", date(2022, 7, 1), 1_000.0, "")]  # fmt: skip
    yearly = dividend_tax.yearly("uk", trades, paid)
    on_trades = tax.yearly_tax("uk", trades)[date(2020, 4, 6)]
    each = dividend_tax.year_tax("uk", paid[:1])
    assert yearly == pytest.approx({date(2020, 4, 6): on_trades + each, date(2022, 4, 6): each})
    assert dividend_tax.total("uk", trades, paid) == pytest.approx(on_trades + 2 * each)
    assert tax.yearly_tax("uk", []) == {}
    assert dividend_tax.total("uk", [], ()) == 0.0
    assert dividend_tax.yearly("uk", (), ()) == {}


def test_tax_carries_a_year_s_loss_to_the_next():
    trades = (
        Trade("A", date(2021, 1, 10), 10, 100.0),
        Trade("A", date(2021, 2, 10), -10, 50.0),
        Trade("B", date(2022, 7, 10), 10, 100.0),
        Trade("B", date(2022, 8, 10), -10, 160.0),
    )
    run = Run(("a",), (0.0,), 0.0, 0.0, trades, False)
    # A loss of 500 in 2020/21 offsets 500 of the 600 gain in 2022/23.
    later = Run(("a",), (0.0,), 0.0, 0.0, trades[2:], False)
    assert dividend_tax.total("us", run.trades, ()) < dividend_tax.total("us", later.trades, ())


# The command


def test_the_evaluate_command_records_and_prints_the_verdict(tmp_path, monkeypatch):
    from tests.test_units import DATASET, STRATEGY, TICKER, _write

    reg = tmp_path / "registry"
    _write(reg, "datasets", "prices", DATASET)
    _write(reg, "tickers", "AAA", TICKER.format(symbol="AAA"))
    _write(reg, "strategies", "hold-a", STRATEGY.format(tickers="AAA"))
    store = Store(tmp_path / "store")
    for line in _walk(40, seed=1):
        seen = datetime.fromisoformat(line["seen_at"])
        store.record(Source("prices", "AAA"), [Bar(line["time"], line["values"])], seen)
    monkeypatch.setattr("open_familyoffice.strategies.implementation", lambda _s: _hold)
    args = ["evaluate", "hold-a", "--store", str(tmp_path / "store"), "--registry", str(reg)]
    out = CliRunner().invoke(cli.main, [*args, "--venue", "ibkr-us-stocks"])
    assert out.exit_code == 0, out.output
    assert out.stdout.startswith("hold-a: ") and "look-ahead oracle" in out.stdout
    stages = [line for line in out.stderr.splitlines() if line.startswith("[")]
    assert stages == [f"[{i}/5] hold-a: {what}" for i, what in enumerate(harness.STAGES, 1)]
    assert harness.STAGES == ("running the strategy", "its search and its benchmarks",
                              "the look-ahead oracle", "its reports",
                              "the verdict and its checks")  # its progress (#1120)  # fmt: skip
    assert len(store.evaluations("strategies", "hold-a")) == 1


def test_the_evaluate_command_refuses_an_unknown_strategy_or_one_with_no_code(tmp_path):
    from tests.test_units import DATASET, STRATEGY, TICKER, _write

    reg = tmp_path / "registry"
    _write(reg, "datasets", "prices", DATASET)
    _write(reg, "tickers", "AAA", TICKER.format(symbol="AAA"))
    _write(reg, "strategies", "hold-a", STRATEGY.format(tickers="AAA"))
    args = ["--store", str(tmp_path / "s"), "--registry", str(reg)]
    out = CliRunner().invoke(cli.main, ["evaluate", "nope", *args])
    assert out.exit_code != 0 and "no strategy 'nope' in the registry" in out.output
    out = CliRunner().invoke(cli.main, ["evaluate", "hold-a", *args])
    assert out.exit_code != 0 and "hold-a has no rule, and no code in strategies/" in out.output


def test_selling_out_of_a_ticker_trades_its_whole_holding():
    m = _two()
    run = simulate(m, lambda now, _w: {"A": 1.0} if now == m.times[0] else {}, FREE, 1000.0)
    assert [t.quantity for t in run.trades] == [10.0, -10.0]  # 1,000 at 100, then all of it
    assert run.turnover == pytest.approx(1.0)


def test_a_dividend_buys_units_so_the_sales_match_the_weights():
    # A pays 10 at day 1. The weights reinvest it, so the units buy 10 × 10 / 110 more.
    lines = [_line(0, {"Close": 100.0}), _line(1, {"Close": 110.0, "Dividends": 10.0}),
             _line(2, {"Close": 110.0}), _line(3, {"Close": 110.0})]  # fmt: skip
    m = market({"A": lines}, AT)
    targets = {m.times[0]: {"A": 1.0}, m.times[1]: {"A": 0.5}, m.times[2]: {}}
    run = simulate(m, lambda now, _w: targets.get(now, {}), FREE, 1000.0)
    bought, reinvested, part, rest = run.trades
    assert (bought.quantity, bought.day) == (pytest.approx(10.0), m.times[0].date())
    assert reinvested.quantity == pytest.approx(10 * 10 / 110)
    assert (reinvested.day, reinvested.price, reinvested.costs) == (m.times[1].date(), 110.0, 0.0)
    assert part.quantity == pytest.approx(-1200 * 0.5 / 110)  # half of what the weights hold
    assert rest.quantity == pytest.approx(-1200 * 0.5 / 110)  # the rest, and no more
    assert sum(t.quantity for t in run.trades) == pytest.approx(0.0)
    assert after_tax("uk", list(run.trades), [], date(2024, 1, 4))  # the matching accepts it


def test_trimming_after_years_of_dividends_never_sells_more_than_is_held():
    # Each period pays 2%, and the weight steps down from 1 to 0 by 0.1: nine trims, then out.
    lines = [_line(d, {"Close": 100.0, "Dividends": 2.0} if d else {"Close": 100.0})
             for d in range(12)]  # fmt: skip
    m = market({"A": lines}, AT)
    steps = {t: {"A": round(1 - i / 10, 1)} for i, t in enumerate(m.times[:10])}
    run = simulate(m, lambda now, _w: {k: v for k, v in steps.get(now, {}).items() if v}, FREE,
                   1000.0)  # fmt: skip
    held = 0.0
    for t in run.trades:
        held += t.quantity
        assert held > -1e-9
    assert held == pytest.approx(0.0)
    assert after_tax("uk", list(run.trades), [], date(2024, 2, 1))


def test_a_dividend_on_a_short_or_an_empty_position_buys_nothing():
    lines = [_line(0, {"Close": 100.0}), _line(1, {"Close": 100.0, "Dividends": 5.0}),
             _line(2, {"Close": 100.0})]  # fmt: skip
    m = market({"A": lines}, AT)
    short = simulate(m, lambda now, _w: {"A": -1.0} if now == m.times[0] else {}, FREE, 1000.0)
    assert [t.quantity for t in short.trades] == pytest.approx([-10.0, 10.5])  # no reinvesting
    none = simulate(m, lambda _now, _w: {"A": 0.0}, FREE, 1000.0)
    assert none.trades == ()


def test_selling_out_after_costs_sells_the_units_that_the_costs_left():
    m = _two()  # a fee of 10 a fill leaves the weight worth 9.9 units of A, not 10 (#4000)
    run = simulate(m, lambda now, _w: {"A": 1.0} if now == m.times[0] else {}, FLAT, 1000.0)
    assert [t.quantity for t in run.trades] == pytest.approx([10.0, -9.9])
    assert [t.quantity for t in run.resized] == pytest.approx([-0.1])  # the tax's pool is empty
    small = simulate(m, lambda now, _w: {"A": 1.0} if now == m.times[0] else {}, FLAT, 50.0)
    assert [t.quantity for t in small.trades] == pytest.approx([0.5, -0.4])  # under one unit


def test_a_weight_of_zero_is_not_a_short_position():
    m = _two()
    run = simulate(m, lambda _now, _w: {"A": 1.0, "B": 0.0}, FREE, 1000.0)
    assert not run.short


def test_a_flip_from_long_to_short_trades_both_legs_in_one_sale():
    m = _two()
    targets = {m.times[0]: {"A": 1.0}, m.times[1]: {"A": -1.0}}
    run = simulate(m, lambda now, _w: targets.get(now, {}), FREE, 1000.0)
    assert [t.quantity for t in run.trades][:2] == pytest.approx([10.0, -20.0])  # 10 out, 10 short


def test_the_benchmarks_are_buy_and_hold_then_one_over_n_for_two_or_more():
    from open_familyoffice.evaluation.benchmarks import reset

    m = _two()
    one, two, three = benchmark_runs(m, ["A", "B"], FLAT, 1000.0)
    assert one == simulate(m, buy_and_hold(["A", "B"]), FLAT, 1000.0)
    assert two == simulate(m, reset(["A", "B"]), FLAT, 1000.0)
    assert three == simulate(m, one_over_n(["A", "B"]), FLAT, 1000.0)
    single = market({"A": [_line(d, {"Close": 100.0 + d}) for d in range(3)]}, AT)
    assert len(benchmark_runs(single, ["A"], FLAT, 1000.0)) == 2


def test_the_evaluation_charges_costs_on_its_own_capital():
    reg, s = _registry(["AAA"])
    share = CostModel("bps", lambda p, q, _m: 0.001 * p * q, "https://example.org/", "2026-01-01",
                      CHECKED)  # fmt: skip
    lines = _walk(30, seed=1, ranges=False)
    e = evaluate(reg, {Source("prices", "AAA"): lines}, s, _hold, AT,
                 Settings(share, capital=1000.0))  # fmt: skip
    assert e.metrics["costs"].value == pytest.approx(0.001)  # one buy of 1,000 at 10 bps


def test_a_ticker_left_unchanged_doesnt_stop_the_others_trading():
    m = _two()

    def policy(_now, drifted):
        return {"A": drifted["A"], "B": 0.5} if drifted else {"A": 0.5}

    run = simulate(m, policy, FREE, 1000.0)
    assert [t.asset for t in run.trades] == ["A", "B"]


def test_the_oracle_counts_a_bar_at_now_as_the_present():
    reg, _ = _registry(["AAA"])
    from open_familyoffice.strategies import Data

    oracle = Oracle("AAA")
    data = Data(reg, {Source("prices", "AAA"): [Bar(T0.isoformat(), {"Close": 1.0})]})
    assert oracle(data, T0) == {} and not oracle.saw_future


def test_the_strategy_sees_the_feed_of_the_settings():
    reg, s = _registry(["AAA"])

    def blind(_records, _t, _delay):  # a feed that shows nothing
        return []

    def blindfold(data, _now):  # buys only when it sees no bar
        return {} if data.ticker("AAA") else {"AAA": 1.0}

    lines = _walk(30, seed=1)
    e = evaluate(reg, {Source("prices", "AAA"): lines}, s, blindfold, AT,
                 Settings(FREE, feed=blind))  # fmt: skip
    assert e.metrics["turnover"].value == pytest.approx(1 / 29)  # one buy, then it holds


def test_the_ready_start_reads_through_the_settings_feed(monkeypatch):
    from open_familyoffice.evaluation import market_setup

    reg, s = _registry(["AAA"])
    feeds = []
    monkeypatch.setattr(market_setup, "first_ready", lambda *a, **k: feeds.append(a[5]) and None)

    def blind(_records, _t, _delay):
        return []

    evaluate(reg, {Source("prices", "AAA"): _walk(30, seed=1)}, s, _hold, AT,
             Settings(FREE, feed=blind))  # fmt: skip
    assert feeds == [blind]


def test_stepm_runs_with_five_lags_or_fewer_on_a_short_run(monkeypatch):
    seen = []
    real = verdict.stepm

    def spy(rows, bench, alpha, block, lags, **kwargs):
        seen.append((block, lags, kwargs["seed"]))
        return real(rows, bench, alpha, block, lags, **kwargs)

    monkeypatch.setattr(verdict, "stepm", spy)
    reg, s = _registry(["AAA"])
    swing = _walk(60, seed=2, vol=0.005, pattern=0.004)
    evaluate(
        reg,
        {Source("prices", "AAA"): swing},
        s,
        lambda d, _n: {"AAA": 1.0 if len(d.ticker("AAA")) % 2 else -1.0},
        AT,
        Settings(FREE),
    )
    evaluate(
        reg,
        {Source("prices", "AAA"): swing[:5]},
        s,
        lambda d, _n: {"AAA": 1.0 if len(d.ticker("AAA")) % 2 else -1.0},
        AT,
        Settings(FREE, seed=7),
    )
    assert seen == [(5, 5, 0), (4, 3, 7)]


def test_an_evaluation_is_repeatable_and_carries_its_series():
    reg, s = _registry(["AAA"])
    swing = _walk(60, seed=2, vol=0.005, pattern=0.004)

    def run():
        return evaluate(reg, {Source("prices", "AAA"): swing}, s,
                        lambda d, _n: {"AAA": 1.0 if len(d.ticker("AAA")) % 2 else -1.0}, AT,
                        Settings(FREE))  # fmt: skip

    first = run()
    assert first == run()  # StepM's bootstrap has a fixed seed
    assert len(first.series) == 59 and first.series[0][0] == first.start
    assert first.series[-1][0] == first.end


# What a strategy may see: FRED's vintages and back-filled history (#302)

PULL = datetime(2026, 1, 5, tzinfo=UTC)  # one late pull that back-fills everything


def _backfilled(n, seed):
    """A Yahoo series whose whole history was written by one pull, long after it happened."""
    lines = _walk(n, seed=seed)
    for line in lines:
        line["seen_at"] = PULL.isoformat()
    return lines


def test_a_back_filled_series_can_be_evaluated_before_its_pull():
    reg, s = _registry(["AAA"])
    reg.datasets["yahoo-finance"] = reg.datasets.pop("prices")
    src = Source("yahoo-finance", "AAA")
    reg.tickers["AAA"] = replace(reg.tickers["AAA"], sources=(src,))
    lines = _backfilled(60, seed=1)
    latest = []

    def watch(data, now):
        bars = data.ticker("AAA")
        latest.append((now, datetime.fromisoformat(bars[-1].time) if bars else None))
        return {"AAA": 1.0}

    e = evaluate(reg, {src: lines}, s, watch, AT, Settings(FREE))
    assert len(e.series) == 59  # every period of the 60 closes, all public by AT
    assert latest[0][1] is None  # on the first day, its own close isn't out yet
    latest = latest[1:]
    # At each time, the newest bar it saw closed at least a day before.
    assert all(now - timedelta(days=1) >= seen for now, seen in latest)
    assert all(now - seen < timedelta(days=2) for now, seen in latest)


def test_without_a_back_fill_delay_the_same_history_is_invisible_before_its_pull():
    reg, s = _registry(["AAA"])  # dataset "prices": no back-fill delay
    with pytest.raises(ValueError, match="0 time"):
        evaluate(reg, {Source("prices", "AAA"): _backfilled(60, seed=1)}, s, _hold, AT,
                 Settings(FREE))  # fmt: skip


def test_the_strategy_sees_each_fred_vintage_from_its_release():
    reg, s = _registry(["AAA"])
    rates = Source("fred", "DGS10")
    s = replace(s, datasets=(rates,))
    day = T0 + timedelta(days=10)
    first, second = day + timedelta(days=3), day + timedelta(days=20)
    lines = [{"time": day.isoformat(), "seen_at": PULL.isoformat(),
              "values": {"value": v, "known": k.timestamp()}}
             for v, k in ((4.0, first), (4.25, second))]  # fmt: skip
    seen = {}

    def read(data, now):
        bars = data.series[rates]
        seen[now] = bars[-1].values["value"] if bars else None
        return {"AAA": 1.0}

    evaluate(reg, {Source("prices", "AAA"): _walk(40, seed=2), rates: lines}, s, read, AT,
             Settings(FREE))  # fmt: skip
    times = sorted(seen)
    before = [seen[t] for t in times if t < first]
    between = [seen[t] for t in times if first <= t < second]
    after = [seen[t] for t in times if t >= second]
    assert set(before) == {None} and set(between) == {4.0} and set(after) == {4.25}


@pytest.mark.parametrize(("dataset", "estimated"), [("fred", True), ("prices", False)])
def test_the_strategy_reads_each_fred_value_from_its_estimated_release(dataset, estimated):
    # #1133: days 0-19 are first held by the vintage of day 20. Days 20-39 came out 2 days on.
    reg, s = _registry(["AAA"])
    rates = Source(dataset, "DGS10")
    s = replace(s, datasets=(rates,))
    midnight = T0.replace(hour=0)
    vintage, revised = midnight + timedelta(days=20), midnight + timedelta(days=30)
    obs = [midnight + timedelta(days=d) for d in range(40)]
    strict = [max(vintage, t + timedelta(days=2)) for t in obs]
    lines = [{"time": t.isoformat(), "seen_at": PULL.isoformat(),
              "values": {"value": float(d), "known": strict[d].timestamp()}}
             for d, t in enumerate(obs)]  # fmt: skip
    # A revision of day 5, in the vintage of day 30: it shows from then only.
    lines.append({"time": obs[5].isoformat(), "seen_at": PULL.isoformat(),
                  "values": {"value": 99.0, "known": revised.timestamp()}})  # fmt: skip
    seen = {}

    def read(data, now):
        seen[now] = {b.time: b.values["value"] for b in data.series[rates]}
        # The history on the bars has the same estimate, from the stored lines, applied once.
        assert data.released(dataset, "DGS10") == released(lines, None, estimated=estimated)
        return {"AAA": 1.0}

    evaluate(reg, {Source("prices", "AAA"): _walk(40, seed=2), rates: lines}, s, read, AT,
             Settings(FREE))  # fmt: skip
    for now, bars in seen.items():
        # Estimated: each day from 2 days on. Strict: each day from its vintage on.
        shown = [t for d, t in enumerate(obs)
                 if (t + timedelta(days=2) if estimated else strict[d]) <= now]  # fmt: skip
        assert sorted(bars) == [t.isoformat() for t in shown]
        if obs[5] in shown:
            assert bars[obs[5].isoformat()] == (99.0 if now >= revised else 5.0)
    assert any(seen[now] for now in seen if now < vintage) is estimated


def test_the_market_reads_back_filled_highs_and_lows_for_its_spreads():
    lines = _backfilled(60, seed=1)
    assert market({"AAA": lines}, AT, {"AAA": timedelta(days=1)}).spreads["AAA"]
    with pytest.raises(ValueError, match="0 time"):
        market({"AAA": lines}, AT)  # no delay: unseen until the pull


def test_two_biased_datasets_are_both_named():
    reg, s = _registry(["AAA", "BBB"], survivorship="biased")
    other = replace(reg.datasets["prices"], id="more")
    reg.datasets["more"] = other
    reg.tickers["BBB"] = replace(reg.tickers["BBB"], sources=(Source("more", "BBB"),))
    records = {Source("prices", "AAA"): _walk(30, seed=1), Source("more", "BBB"): _walk(30, seed=2)}
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 0.5, "BBB": 0.5}, AT, Settings(FREE))
    survivorship = next(c for c in e.checks if c.name == "survivorship")
    assert "it reads more, prices, which drop delisted assets" in survivorship.reason


def test_a_universe_of_index_members_warns_with_the_members_it_misses():
    reg, s = _registry(["AAA", "BBB"], survivorship="biased")
    member = {"gt": {"a": {"member": {"index": "sp100"}}, "b": {"value": {"name": "zero"}}}}
    s = replace(s, rule={"score": {"price": {}}, "when": member,
                         "sizing": {"weights": "equal", "side": "long"}},
                parameters={"zero": 0})  # fmt: skip
    reg.datasets["index-history"] = replace(
        reg.datasets["prices"], id="index-history", survivorship="free"
    )
    for t in ("AAA", "BBB"):
        reg.tickers[t] = replace(
            reg.tickers[t], sources=(*reg.tickers[t].sources, Source("index-history", t))
        )
    records = {Source("prices", t): _walk(30, seed=i) for i, t in enumerate(["AAA", "BBB"])}
    records |= {Source("index-history", f"sp100.{t}"): [_line(0, {"member": 1.0})]
                for t in ("AAA", "BBB")}  # fmt: skip
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 0.5, "BBB": 0.5}, AT, Settings(FREE))
    survivorship = next(c for c in e.checks if c.name == "survivorship")
    assert not survivorship.passed
    assert "only 2 of the S&P 100's about 100 members" in survivorship.reason


# The inverse-volatility benchmark (#332)


def _vol_market():
    a = [100.0, 101.0, 99.0, 102.0, 100.0, 150.0]  # calm, then a shock in the last period
    b = [50.0, 55.0, 49.0, 56.0, 50.0, 50.0]  # far more volatile before the shock
    return market({"A": [_line(d, {"Close": c}) for d, c in enumerate(a)],
                   "B": [_line(d, {"Close": c}) for d, c in enumerate(b)]}, AT)  # fmt: skip


def _sd(m, ticker, times):
    moves = [m.closes[ticker][y] / m.closes[ticker][x] - 1 for x, y in pairwise(times)]
    return statistics.stdev(moves)


def test_inverse_volatility_weighs_by_past_volatility_only():
    m = _vol_market()
    policy = inverse_volatility(["A", "B"], m, window=60)
    start = m.times[4]  # before the shock in A's last period
    past = m.times[:5]
    sd = {k: _sd(m, k, past) for k in "AB"}
    total = 1 / sd["A"] + 1 / sd["B"]
    assert policy(start, {}) == pytest.approx({"A": 1 / sd["A"] / total, "B": 1 / sd["B"] / total})
    assert policy(start, {})["A"] > 0.8  # the calm ticker gets most of the weight


def test_inverse_volatility_starts_equal_and_shares_among_flat_tickers():
    m = _vol_market()
    policy = inverse_volatility(["A", "B"], m, window=60)
    assert policy(m.times[0], {}) == {"A": 0.5, "B": 0.5}  # no past return yet
    assert policy(m.times[1], {}) == {"A": 0.5, "B": 0.5}  # one past return
    flat = market({"A": [_line(d, {"Close": 100.0}) for d in range(4)],
                   "B": [_line(d, {"Close": c}) for d, c in enumerate([10.0, 11.0, 10.0, 12.0])]},
                  AT)  # fmt: skip
    assert inverse_volatility(["A", "B"], flat, 60)(flat.times[3], {}) == {"A": 1.0}
    two = market({"A": [_line(d, {"Close": 100.0}) for d in range(4)],
                  "B": [_line(d, {"Close": 50.0}) for d in range(4)],
                  "C": [_line(d, {"Close": c}) for d, c in enumerate([10.0, 11.0, 10.0, 12.0])]},
                 AT)  # fmt: skip
    assert inverse_volatility(["A", "B", "C"], two, 60)(two.times[3], {}) == {"A": 0.5, "B": 0.5}


def test_inverse_volatility_reads_only_its_window():
    m = _vol_market()
    short = inverse_volatility(["A", "B"], m, window=2)(m.times[4], {})
    last = m.times[2:5]  # two periods
    sd = {k: _sd(m, k, last) for k in "AB"}
    total = 1 / sd["A"] + 1 / sd["B"]
    assert short == pytest.approx({"A": 1 / sd["A"] / total, "B": 1 / sd["B"] / total})


def test_the_evaluation_reports_the_inverse_volatility_excess_without_judging_it():
    reg, s = _registry(["AAA", "BBB"])
    records = {Source("prices", t): _walk(60, seed=i) for i, t in enumerate(["AAA", "BBB"])}
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 0.5, "BBB": 0.5}, AT, Settings(FREE))
    assert "excess over inverse volatility" in e.metrics
    # The verdict's excess is still the smaller of buy-and-hold's and 1/N's.
    one = evaluate(reg, {Source("prices", "AAA"): _walk(60, seed=0)},
                   replace(s, tickers=("AAA",)), _hold, AT, Settings(FREE))  # fmt: skip
    assert "excess over inverse volatility" not in one.metrics


def test_tax_adds_each_tax_year_once_in_order():
    trades = (Trade("A", date(2021, 5, 1), 100, 100.0), Trade("A", date(2021, 5, 3), -50, 300.0),
              Trade("A", date(2022, 6, 1), -50, 400.0))  # fmt: skip
    run = Run(("a",), (0.0,), 0.0, 0.0, trades, False)
    first = after_tax("uk", trades, [], date(2021, 5, 1))
    second = after_tax("uk", trades, [], date(2022, 6, 1), carried=first.carried)
    assert dividend_tax.total("uk", run.trades, ()) == pytest.approx(first.tax + second.tax)
    assert first.tax > 0 and second.tax > 0


@pytest.mark.parametrize(("regime", "kept"), [("us", 1.0), ("uk", 0.85), ("ae", 0.70)])
def test_a_us_dividend_is_paid_net_of_the_regimes_withholding(regime, kept):
    reg, s = _registry(["AAA"])
    lines = _walk(120, seed=5)
    lines[60]["values"]["Dividends"] = 2.0
    e = evaluate(reg, {Source("prices", "AAA"): lines}, s, _hold, AT,
                 Settings(FREE, regime=regime))  # fmt: skip
    gross = evaluate(reg, {Source("prices", "AAA"): lines}, s, _hold, AT,
                     Settings(FREE, regime="us"))  # fmt: skip
    at = {t: r for t, r, _ in e.series}
    paid = {t: r for t, r, _ in gross.series}
    day = (T0 + timedelta(days=60)).isoformat()
    previous = lines[59]["values"]["Close"]
    assert at[day] == pytest.approx(paid[day] - (1 - kept) * 2.0 / previous)
    assert {t: r for t, r in at.items() if t != day} == pytest.approx(
        {t: r for t, r in paid.items() if t != day})  # fmt: skip
    if regime == "uk":
        # UK dividend tax credits the 15% US withholding only when the ticker's currency reaches m.
        flat = [_line(d, {"Close": 100.0, "Dividends": 5.0} if d == 15 else {"Close": 100.0})
                for d in range(30)]  # fmt: skip
        cash = evaluate(reg, {Source("prices", "AAA"): flat}, s, lambda _d, _n: {}, AT,
                        Settings(FREE, regime="uk"))  # fmt: skip
        assert cash.metrics["excess after tax"].value < -0.0011


# Acting once per period of the horizon, as the tick does (#835)


def _daily_market(days):
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(days)]
    closes = {"AAA": {t: 100.0 * 1.01**i for i, t in enumerate(times)}}
    return Market(times, closes, {"AAA": {}}, {"AAA": {}})


def test_a_monthly_horizon_acts_only_at_the_first_time_of_each_month():
    asked = []

    def policy(now, drifted):
        asked.append(now)
        return {"AAA": 0.5}

    m = _daily_market(70)  # 1 January to 10 March
    run = simulate(m, policy, FREE, CAPITAL, "monthly")
    assert [t.date() for t in asked] == [date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]
    assert [t.day for t in run.trades] == [date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]
    assert run.held[1]["AAA"] > 0.5  # it rose, and the weight drifted with it
    assert run.held[31]["AAA"] == 0.5  # 1 February: back to the target


def test_with_no_horizon_or_a_daily_one_the_policy_acts_at_every_time():
    m = _daily_market(10)
    for horizon in (None, "daily"):
        asked = []

        def policy(now, _drifted, asked=asked):
            asked.append(now)
            return {"AAA": 0.5}

        simulate(m, policy, FREE, CAPITAL, horizon)
        assert asked == m.times[:-1]


def test_an_evaluation_acts_at_the_strategy_s_horizon():
    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(120, seed=5)}
    swing = lambda data, _now: {"AAA": 1.0 if len(data.ticker("AAA")) % 2 else 0.5}  # noqa: E731
    daily = evaluate(reg, records, replace(s, horizon="daily"), swing, AT, Settings(FREE))
    monthly = evaluate(reg, records, replace(s, horizon="monthly"), swing, AT, Settings(FREE))
    assert monthly.metrics["turnover"].value < daily.metrics["turnover"].value / 5


# Each currency pair pays the FX venue's fee, whatever the run's venue (#1189)


def _fx_market():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(3)]
    prices = {"EURUSD": 1.08, "USDJPY": 150.0, "SPY": 50.0}
    closes = {t: {when: p for when in times} for t, p in prices.items()}
    pairs = {"EURUSD": {}, "USDJPY": {}}  # a pair is a ticker with an entry in carry
    return Market(times, closes, {t: {} for t in prices}, {t: {} for t in prices}, carry=pairs)


def _fees(run):
    return {t.asset: t.costs for t in run.trades}


def test_a_pair_pays_the_fx_fee_and_a_stock_the_run_s_venue_in_one_book():
    m = _fx_market()
    stocks, fx = VENUES["ibkr-us-stocks"], VENUES[FX_VENUE]
    book = {"EURUSD": 0.5, "USDJPY": 0.5, "SPY": 0.4}
    capital = 100_000_000.0  # large enough that each pair's fee is above the minimum
    fees = _fees(simulate(m, lambda _n, _d: book, stocks, capital, "monthly"))
    # The same 50 million of each pair pays 0.2 bp of its value: EURUSD and USDJPY alike.
    assert fees["EURUSD"] == pytest.approx(fx.fee(1.0, 0.5 * capital, False))
    assert fees["EURUSD"] == pytest.approx(fees["USDJPY"]) == pytest.approx(1000.0)
    # The stock pays IBKR's stock fee, as before: USD 0.005 a share on 800,000 shares.
    assert fees["SPY"] == pytest.approx(stocks.fee(50.0, 0.4 * capital / 50.0, False))
    assert fees["SPY"] == pytest.approx(4000.0)


def test_a_small_pair_fill_pays_the_fx_minimum_an_order():
    fees = _fees(simulate(_fx_market(), lambda _n, _d: {"EURUSD": 0.01}, FREE, CAPITAL))
    assert fees == {"EURUSD": IBKR_FX_MINIMUM}  # 0.2 bp of 1,000 is 0.02, below the minimum


def test_a_stock_fill_is_unchanged_with_no_pair_in_the_market():
    m = replace(_fx_market(), carry={})  # no pair: every fill pays the run's venue
    fees = _fees(simulate(m, lambda _n, _d: {"EURUSD": 0.5, "SPY": 0.4}, FLAT, CAPITAL))
    assert fees == {"EURUSD": 10.0, "SPY": 10.0}


# Buy and hold keeps a pair's notional at the book's value (#1459)


def _carry_market(days=4):
    """USDJPY with a flat spot, a carry of 0.1% and bills of 0.05% each period, and a stock."""
    times = [datetime(2024, 1, 30, tzinfo=UTC) + timedelta(days=d) for d in range(days)]
    closes = {"USDJPY": dict.fromkeys(times, 150.0),
              "SPY": {t: 50.0 * 1.01**i for i, t in enumerate(times)}}  # fmt: skip
    ends, empty = times[1:], {t: {} for t in closes}
    return Market(times, closes, empty, dict(empty), cash=dict.fromkeys(ends, 0.0005),
                  carry={"USDJPY": dict.fromkeys(ends, 0.001)})  # fmt: skip


def test_buy_and_hold_of_a_pair_keeps_its_full_weight_and_earns_carry_on_the_whole_book():
    m = _carry_market()
    run, _other = benchmark_runs(m, ["USDJPY"], FREE, CAPITAL)
    # Each period the pair is all of the book, and the book earns the carry and the bills. Each
    # fill, the first buy and each resize, pays the FX venue's minimum of USD 2 (#1189).
    assert [h["USDJPY"] for h in run.held] == pytest.approx([1.0] * 3)
    assert [t.costs for t in run.trades] == [IBKR_FX_MINIMUM] * 3
    books = [CAPITAL * math.prod(1 + r for r in run.returns[:i]) for i in range(3)]
    assert run.returns == pytest.approx([(1 - IBKR_FX_MINIMUM / b) * 1.0015 - 1 for b in books])


def test_buy_and_hold_resizes_a_pair_once_each_period_of_the_horizon():
    m = _carry_market()  # 30 and 31 January, then 1 and 2 February
    run = simulate(m, resized(buy_and_hold(["USDJPY"]), m.carry, "monthly"), FREE, CAPITAL)
    drifted = 1 / 1.0015  # the spot is flat, and the book grew by the carry and the bills
    assert [h["USDJPY"] for h in run.held] == pytest.approx([1.0, drifted, 1.0])
    assert len(run.trades) == 2  # the first buy, then a resize at the start of February
    # The default benchmark and a named one resize at the strategy's horizon too.
    assert benchmark_runs(m, ["USDJPY"], FREE, CAPITAL, "monthly") == [run, run]
    named = benchmarks._single_run(None, {}, "USDJPY", m, AT, Settings(FREE), "monthly")
    assert named == run
    s = Strategy("s", "S", "D", "monthly", "prelive", ("USDJPY",), ())
    assert benchmarks.named_runs(None, {}, s, m, AT, Settings(FREE)) == [run, run]


@pytest.mark.parametrize("horizon", ["hourly", None])
def test_buy_and_hold_resizes_a_pair_at_most_once_a_day(horizon):
    hours = [datetime(2024, 1, 1, 20, tzinfo=UTC) + timedelta(hours=h) for h in range(6)]
    m = replace(_carry_market(), times=hours, closes={"USDJPY": dict.fromkeys(hours, 150.0)},
                cash=dict.fromkeys(hours[1:], 0.0005),
                carry={"USDJPY": dict.fromkeys(hours[1:], 0.001)})  # fmt: skip
    run, _other = benchmark_runs(m, ["USDJPY"], FREE, CAPITAL, horizon)
    # A forward rolls once a day: the first buy at 20:00, then one resize at midnight.
    assert [t.day for t in run.trades] == [date(2024, 1, 1), date(2024, 1, 2)]
    drift = [1.0015**-k for k in range(4)]  # each hour the book grows by the carry and the bills
    assert [h["USDJPY"] for h in run.held] == pytest.approx([*drift, 1.0], rel=1e-4)


def test_the_competitor_reuses_the_benchmark_run_when_it_is_the_same_ticker(monkeypatch):
    m = _carry_market()
    reg = Registry({}, {"USDJPY": Ticker("USDJPY", "USDJPY", "fx", "X", True, "USD", ())}, {}, {})
    s = Strategy("s", "S", "D", "monthly", "prelive", ("USDJPY",), (), benchmark="USDJPY")
    monkeypatch.setitem(benchmarks.COMPETITORS, "fx", "USDJPY")
    monkeypatch.setattr(benchmarks, "_single_run", lambda *_a: pytest.fail("not reused"))
    held = benchmark_runs(m, ["USDJPY"], FREE, CAPITAL)[0]
    assert benchmarks.competitor_run(reg, {}, s, held, m, AT, Settings(FREE)) == ("USDJPY", held)


def test_buy_and_hold_lets_a_stock_drift_beside_a_pair():
    m = _carry_market()
    run = benchmark_runs(m, ["USDJPY", "SPY"], FREE, CAPITAL)[0]
    # SPY takes half the capital and earns 1%; the other half earns the bills; the pair carries.
    gross = 0.5 * 0.01 + 0.5 * 0.0005 + 0.5 * 0.001
    assert run.held[1] == pytest.approx({"USDJPY": 0.5, "SPY": 0.5 * 1.01 / (1 + gross)})


# Tickers that list late or stop (#854)


def _span_market():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(6)]
    early = {t: 100.0 + i for i, t in enumerate(times[:4])}  # stops after day 3
    late = {t: 50.0 + i for i, t in enumerate(times) if i >= 2}  # lists on day 2
    return Market(times, {"EARLY": early, "LATE": late}, {"EARLY": {}, "LATE": {}},
                  {"EARLY": {}, "LATE": {}})  # fmt: skip


def test_a_ticker_is_held_only_while_it_has_closes():
    m = _span_market()
    run = simulate(m, lambda _n, _d: {"EARLY": 0.5, "LATE": 0.5}, FREE, CAPITAL)
    held = [set(h) for h in run.held]
    assert held[0] == held[1] == {"EARLY"}  # LATE isn't listed before day 2
    assert held[2] == {"EARLY", "LATE"}
    assert held[3] == held[4] == {"LATE"}  # EARLY stopped after day 3: sold at its last close
    sold = [t for t in run.trades if t.asset == "EARLY" and t.quantity < 0]
    assert sold and sold[-1].day == m.times[3].date() and sold[-1].price == 103.0


def test_inverse_volatility_weighs_only_the_tickers_with_a_full_window():
    m = _span_market()
    weights = inverse_volatility(["EARLY", "LATE"], m, 2)(m.times[3], {})
    assert set(weights) == {"EARLY"} and weights["EARLY"] == pytest.approx(1.0)
    both = inverse_volatility(["EARLY", "LATE"], m, 1)(m.times[3], {})
    assert set(both) == {"EARLY", "LATE"}
    gone = inverse_volatility(["EARLY", "LATE"], m, 5)(m.times[5], {})
    assert gone == {"EARLY": 0.5, "LATE": 0.5}  # no ticker has the whole window: equal
    # During warm-up (hi - lo < window), LATE is missing m.times[0] so only EARLY is scored.
    warmup = inverse_volatility(["EARLY", "LATE"], m, 60)(m.times[3], {})
    assert set(warmup) == {"EARLY"} and warmup["EARLY"] == pytest.approx(1.0)


def test_a_ticker_with_only_two_closes_is_held_between_them():
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(2)]
    m = Market(times, {"A": {times[0]: 10.0, times[1]: 11.0}}, {"A": {}}, {"A": {}})
    run = simulate(m, lambda _n, _d: {"A": 1.0}, FREE, CAPITAL)
    assert run.held == ({"A": 1.0},) and run.returns[0] == pytest.approx(0.1)


def test_a_zero_weight_is_not_a_short():
    m = _span_market()
    assert not simulate(m, lambda _n, _d: {"EARLY": 0.0}, FREE, CAPITAL).short


def test_the_benchmarks_share_among_the_tickers_listed_then():
    from open_familyoffice.evaluation.benchmarks import buy_and_hold as hold
    from open_familyoffice.evaluation.benchmarks import listed
    from open_familyoffice.evaluation.benchmarks import one_over_n as even

    m = _span_market()  # EARLY trades days 0 to 3, LATE days 2 to 5
    assert even(["EARLY", "LATE"], m)(m.times[0], {}) == {"EARLY": 1.0}
    assert even(["EARLY", "LATE"], m)(m.times[2], {}) == {"EARLY": 0.5, "LATE": 0.5}
    assert even(["EARLY", "LATE"], m)(m.times[4], {}) == {"LATE": 1.0}
    held = hold(["EARLY", "LATE"], m)
    assert held(m.times[0], {}) == {"EARLY": 1.0}
    assert held(m.times[1], {"EARLY": 0.7}) == {"EARLY": 0.7}
    assert held(m.times[2], {"EARLY": 0.7}) == {"EARLY": 0.5, "LATE": 0.5}  # LATE lists (#1422)
    assert even(["EARLY", "LATE"])(m.times[0], {}) == {"EARLY": 0.5, "LATE": 0.5}  # no market
    late = m.times[0] - timedelta(days=1)  # before any ticker lists: every ticker
    assert listed(["EARLY", "LATE"], m, late) == ["EARLY", "LATE"]
    runs = benchmark_runs(m, ["EARLY", "LATE"], FREE, CAPITAL)
    assert runs[2].held[0] == {"EARLY": 1.0} and runs[2].held[2] == {"EARLY": 0.5, "LATE": 0.5}
    assert runs[0].held[0] == {"EARLY": 1.0}  # buy and hold shares the start among the listed


def test_a_strategy_holding_an_unadjusted_future_is_warned_of_its_rolls():
    from open_familyoffice.costs.contracts import Contract

    reg, s = _registry(["AAA", "BBB"])
    future = replace(reg.tickers["AAA"], market="futures",
                     contract=Contract(1.0, ("H",), "front month", "provider", "none"))  # fmt: skip
    adjusted = replace(future, contract=replace(future.contract, adjustment="ratio"))
    records = {Source("prices", t): _walk(120, seed=i) for i, t in enumerate(["AAA", "BBB"])}
    for tickers, warned in (({"AAA": future}, True), ({"AAA": adjusted}, False), ({}, False)):
        r = Registry(reg.datasets, {**reg.tickers, **tickers}, reg.strategies, {})
        e = evaluate(r, records, s, lambda _d, _n: {"AAA": 0.5, "BBB": 0.5}, AT, Settings(FREE))
        checks = {c.name: c for c in e.checks}
        assert ("futures roll" in checks) == warned
    r = Registry(reg.datasets, {**reg.tickers, "AAA": future}, reg.strategies, {})
    e = evaluate(r, records, s, lambda _d, _n: {"AAA": 0.5, "BBB": 0.5}, AT, Settings(FREE))
    roll = next(c for c in e.checks if c.name == "futures roll")
    names = [c.name for c in e.checks]  # added after the others, which stay
    assert names.index("futures roll") > names.index("regulated venues") > names.index("tax")
    assert roll.passed is False and roll.reason == (
        "a warning that doesn't change the verdict (#464): AAA put one contract after another, "
        "unadjusted, so each roll is a price jump in the returns that no one could trade"
    )


def test_a_ticker_s_quoted_spread_reaches_the_evaluation_s_costs():
    from open_familyoffice.costs.quotes import Spread

    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(60, seed=1)}
    plain = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    quoted = replace(reg.tickers["AAA"], spread=Spread(50.0, date(2000, 1, 1), "x", "2026-01-01"))
    reg = replace(reg, tickers={"AAA": quoted})
    wide = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    assert wide.metrics["costs"].value > plain.metrics["costs"].value


def test_a_ticker_s_quoted_spread_reaches_a_portfolio_s_costs():
    from open_familyoffice.costs.quotes import Spread
    from open_familyoffice.portfolios import evaluate_portfolio
    from tests.test_portfolios import TARGETS, _world

    reg, p, records = _world()
    plain = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    quoted = replace(reg.tickers["AAA"], spread=Spread(50.0, date(2000, 1, 1), "x", "2026-01-01"))
    reg = replace(reg, tickers={**reg.tickers, "AAA": quoted})
    wide = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert wide.metrics["costs"].value > plain.metrics["costs"].value


def test_gaps_in_the_data_are_counted_for_a_daily_strategy_only():
    reg, s = _registry(["AAA"])
    holed = [line for i, line in enumerate(_walk(60, seed=2)) if not 20 <= i < 35]
    records = {Source("prices", "AAA"): holed}
    daily = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    weekly = evaluate(reg, records, replace(s, horizon="weekly"), _hold, AT, Settings(FREE))
    reason = {e.checks[-1].reason for e in (daily, weekly) if e.checks[-1].name == "data quality"}
    assert len(reason) == 2  # the daily one names the gap, the weekly one doesn't count it


def test_a_hole_in_a_ticker_that_the_rule_only_reads_is_in_the_record():
    reg, s = _registry(["AAA", "GATE"])
    s = replace(s, tickers=("AAA",), reads=("GATE",), horizon="monthly")
    walk = _walk(120, seed=2)
    records = {Source("prices", "AAA"): walk, Source("prices", "GATE"): walk[:20] + walk[60:]}
    sim, holed = harness.evaluated(reg, records, s, _hold, AT, Settings(FREE))
    whole = evaluate(reg, {**records, Source("prices", "GATE"): walk}, s, _hold, AT, Settings(FREE))
    reasons = [c.reason for c in holed.checks if "GATE (read, not held)" in c.reason]
    assert len(reasons) == 2 and "1 gaps of more than 31 days" in reasons[1]
    assert sum("GATE (read, not held)" in c.reason for c in whole.checks) == 1
    assert holed.verdict == whole.verdict
    assert [c.reason for c in sim.checks][-2:] == reasons  # the cached bundle keeps them
    assert sim.used and not any("read_checks" in name for name in sim.used)  # its key does not


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, True])
def test_simulate_rejects_non_finite_policy_weights_with_time_and_ticker(bad):
    m = _two()
    # Reject on the bar where the bad weight appears, even on a later bar or unlisted ticker bar.
    pol = lambda now, _w: {"A": bad} if now == m.times[1] else {"A": 0.5}  # noqa: E731
    with pytest.raises(ValueError, match=f"^{re.escape(m.times[1].isoformat())}: weight for 'A'"):
        simulate(m, pol, FREE, 1000.0)
    # A NaN weight on a ticker that is not listed on the first bar is still rejected, not dropped.
    late = replace(m, closes={**m.closes, "LATE": {m.times[2]: 10.0}})
    with pytest.raises(
        ValueError, match=f"^{re.escape(m.times[0].isoformat())}: weight for 'LATE'"
    ):
        simulate(late, lambda _n, _w: {"LATE": bad}, FREE, 1000.0)


@pytest.mark.parametrize("ticker", ["ZZZ", "EMPTY"])
def test_simulate_rejects_unknown_or_unpriced_tickers_with_time_and_ticker(ticker):
    m = _two()
    with_empty = replace(m, closes={**m.closes, "EMPTY": {}})
    pol = lambda now, _w: {ticker: 0.5} if now == m.times[1] else {"A": 0.5}  # noqa: E731
    msg = f"^{re.escape(m.times[1].isoformat())}: {ticker!r} has no closes in the market$"
    with pytest.raises(ValueError, match=msg):
        simulate(with_empty, pol, FREE, 1000.0)


def test_simulate_accepts_valid_finite_weights_including_late_listed_tickers():
    m = _two()
    # LATE has closes on the last two bars only; finite weights before listing go to cash cleanly.
    times = [*m.times, m.times[-1] + timedelta(days=1)]
    closes = {
        "A": {**m.closes["A"], times[3]: 121.0},
        "LATE": {times[2]: 50.0, times[3]: 55.0},
    }
    divs = {"A": {times[1]: 1.0, times[2]: 1.0}, "LATE": {}}
    extended = Market(times, closes, divs, {"A": {}, "LATE": {}})
    run = simulate(extended, lambda _n, _w: {"A": 0.5, "LATE": 0.5}, FREE, 1000.0)
    assert len(run.returns) == 3 and all(math.isfinite(r) for r in run.returns)
    assert run.held[0] == {"A": 0.5} and run.held[2] == {"A": 0.5, "LATE": 0.5}
    assert len(run.dividends) == 2


# A ticker whose prices end (#1393)


def _live(data, now):
    """Equal weights on each ticker with bars, as a rule that reads its prices does."""
    live = [t for t in ("AAA", "GONE") if data.ticker(t)]
    return {t: 1.0 / len(live) for t in live}


def test_a_ticker_whose_prices_end_leaves_the_rule_and_its_weight_goes_on_working():
    from open_familyoffice.strategies import ENDED

    reg, s = _registry(["AAA", "GONE"])
    gone_after = 5  # its last bar is on day 5, as a delisting
    gone = [_line(d, {"Close": 50.0}) for d in range(gone_after + 1)]
    records = {Source("prices", "AAA"): [_line(d, {"Close": 100.0 + d}) for d in range(40)],
               Source("prices", "GONE"): gone}  # fmt: skip
    run = simulate(market(records_by_ticker(records), AT), harness.strategy_policy(
        reg, s, records, _live), FREE, 1000.0)  # fmt: skip
    # Each period's holdings, by the time the rule chose them: the period's start.
    held = dict(zip((m.isoformat() for m in market(records_by_ticker(records), AT).times),
                    run.held, strict=False))  # fmt: skip
    last = T0 + timedelta(days=gone_after)
    assert held[(last - timedelta(days=1)).isoformat()] == {"AAA": 0.5, "GONE": 0.5}
    # From its last bar it can't trade, so it is sold. Up to ENDED after that bar, the rule
    # still counts it, so its half waits in cash.
    assert held[last.isoformat()] == held[(last + ENDED).isoformat()] == {"AAA": 0.5}
    # After it, the rule leaves it out, and all the weight goes to the live ticker.
    assert held[(last + ENDED + timedelta(days=1)).isoformat()] == {"AAA": 1.0}
    assert run.held[-1] == {"AAA": 1.0}
    assert sum(t.asset == "GONE" and t.quantity < 0 for t in run.trades) == 1  # sold in full


def records_by_ticker(records):
    return {src.symbol: lines for src, lines in records.items()}


def test_a_rule_reads_no_bars_of_a_ticker_once_its_prices_have_ended():
    from open_familyoffice.strategies import ENDED, Data

    reg, _ = _registry(["AAA"])
    bars = [Bar(T0.isoformat(), {"Close": 1.0})]
    series = {Source("prices", "AAA"): bars}
    assert Data(reg, series).ticker("AAA") == bars  # with no time, as before
    assert Data(reg, series, now=T0 + ENDED).ticker("AAA") == bars  # at the edge: still on
    assert Data(reg, series, now=T0 + ENDED + timedelta(seconds=1)).ticker("AAA") == []
    assert Data(reg, {Source("prices", "AAA"): []}, now=T0).ticker("AAA") == []
