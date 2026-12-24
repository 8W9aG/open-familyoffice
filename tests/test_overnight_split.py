"""A daily strategy's return, split into its overnight and intraday parts (#648)."""

import random
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs.costs import CHECKED, CostModel
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.evaluation.betas import regression
from open_familyoffice.evaluation.harness import Market, Run, Settings, evaluate, market
from open_familyoffice.overnight import split
from open_familyoffice.overnight.opens import AT_OPEN
from open_familyoffice.strategies import harness_series
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2020, 1, 1, 21, tzinfo=UTC)
AT = datetime(2022, 6, 1, tzinfo=UTC)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)
SPY = Source("prices", "SPY")


def _line(day, values):
    t = T0 + timedelta(days=day)
    return {"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
            "values": values}  # fmt: skip


def _bars(steps, start=100.0):
    """Daily lines from (overnight, intraday) steps, after a first bar at ``start``."""
    lines, close = [_line(0, {"Open": start, "Close": start})], start
    for day, (night, session) in enumerate(steps, start=1):
        opened = close * (1 + night)
        close = opened * (1 + session)
        lines.append(_line(day, {"Open": opened, "Close": close}))
    return lines


def _run(m, held):
    n = len(m.times) - 1
    return Run(tuple(t.isoformat() for t in m.times[1:]), (0.0,) * n, 0.0, 0.0, (), False,
               tuple(held for _ in range(n)))  # fmt: skip


def _market(lines):
    """The market of some tickers' lines, and each ticker's intraday returns."""
    intraday = {t: split.sessions(ls, AT, None) for t, ls in lines.items()}
    return market(lines, AT), intraday


def _registry(tickers, horizon="daily"):
    data = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",),
                   "free", "derived")  # fmt: skip
    units = {t: Ticker(t, t, "equities", "X", True, "USD", (Source("prices", t),))
             for t in tickers}  # fmt: skip
    s = Strategy("s", "S", "D", horizon, "prelive", ("AAA",), ())
    return Registry({"prices": data}, units, {"s": s}, {}), s


# One ticker's parts


def test_a_split_and_a_dividend_fall_overnight_and_the_parts_compound_to_close_to_close():
    after = {"Open": 50.0, "Close": 51.0, "Stock Splits": 2.0, "Dividends": 0.5}
    m, intraday = _market({"A": [_line(0, {"Open": 99.0, "Close": 100.0}), _line(1, after)]})
    (night, day) = split.run_parts(_run(m, {"A": 1.0}), m, intraday)[0]
    assert day == pytest.approx(51.0 / 50.0 - 1)  # the split doesn't touch the session
    assert (1 + night) * (1 + day) == pytest.approx((51.0 + 0.5) / 50.0)  # 100 is 50 after it
    assert night == pytest.approx(51.5 / 50.0 / 1.02 - 1)


@pytest.mark.parametrize("values", [
    {"Close": 110.0},  # no open
    {"Open": 0.0, "Close": 110.0},  # an open at 0
    {"Open": -1.0, "Close": 110.0},
    {"Open": 105.0, "Close": 0.0},  # a close at 0
    {"Open": 105.0, "Close": -1.0},
    {"Open": 105.0},
])  # fmt: skip
def test_a_bar_without_an_open_and_a_close_above_0_has_no_session(values):
    assert split.sessions([_line(1, values)], AT, None) == {}


def test_a_session_is_the_close_over_the_open_even_below_1():
    found = split.sessions([_line(1, {"Open": 0.5, "Close": 1.0})], AT, None)
    assert list(found.values()) == [1.0]


@pytest.mark.parametrize(("closes", "day"), [
    ({0: 100.0, 1: 110.0}, None),  # no session at the end
    ({0: 0.0, 1: 110.0}, 0.01),  # no close above 0 at the start
    ({0: -5.0, 1: 110.0}, 0.01),  # a futures close below 0
    ({1: 110.0}, 0.01),  # no close at the start
    ({0: 100.0}, 0.01),  # no close at the end
])  # fmt: skip
def test_a_ticker_without_a_session_or_its_closes_has_no_parts(closes, day):
    a, b = T0, T0 + timedelta(days=1)
    m = Market([a, b], {"X": {(a, b)[k]: v for k, v in closes.items()}}, {}, {})
    intraday = {} if day is None else {trading_date(b): day}
    assert split.parts(m, "X", a, b, intraday) is None


def test_a_close_at_or_below_0_at_the_end_still_splits():
    a, b = T0, T0 + timedelta(days=1)
    m = Market([a, b], {"X": {a: 100.0, b: -5.0}}, {}, {})
    assert split.parts(m, "X", a, b, {trading_date(b): 0.0}) == pytest.approx((-1.05, 0.0))


# The run's parts


def test_a_strategy_that_earns_only_overnight_shows_its_whole_return_there():
    m, intraday = _market({"A": _bars([(0.01, 0.0)] * 5)})
    out = split.report(_run(m, {"A": 1.0}), m, intraday, None)
    assert out["overnight mean"].value == pytest.approx(0.01)
    assert out["intraday mean"].value == pytest.approx(0.0)
    assert out["overnight periods"].value == 5
    assert "overnight alpha, SPY" not in out  # no SPY, no alpha


def test_each_part_is_the_weighted_sum_of_the_tickers_parts():
    m, intraday = _market({"A": _bars([(0.01, 0.02)] * 3), "B": _bars([(-0.03, 0.04)] * 3)})
    (night, day), *_ = split.run_parts(_run(m, {"A": 0.5, "B": -0.25}), m, intraday)
    assert night == pytest.approx(0.5 * 0.01 - 0.25 * -0.03)
    assert day == pytest.approx(0.5 * 0.02 - 0.25 * 0.04)


def test_a_period_drops_out_when_a_held_ticker_has_no_open_but_not_for_a_weight_of_0():
    lines = _bars([(0.01, 0.0)] * 3)
    del lines[2]["values"]["Open"]
    m, intraday = _market({"A": lines, "B": _bars([(0.02, 0.0)] * 3)})
    assert split.run_parts(_run(m, {"A": 1.0}), m, intraday)[1] is None
    kept = split.run_parts(_run(m, {"A": 0.0, "B": 1.0}), m, intraday)[1]
    assert kept == pytest.approx((0.02, 0.0))
    assert split.run_parts(_run(m, {"A": 1.0}), m, {}) == [None] * 3  # no sessions read
    assert split.run_parts(_run(m, {}), m, intraday) == [(0.0, 0.0)] * 3  # cash has no parts


def test_a_run_with_fewer_weights_than_periods_is_refused():
    m, intraday = _market({"A": _bars([(0.01, 0.0)] * 3)})
    run = _run(m, {"A": 1.0})
    with pytest.raises(ValueError, match="shorter"):
        split.run_parts(replace(run, held=run.held[:-1]), m, intraday)


def test_a_future_on_its_contract_s_own_prices_has_no_parts():
    m, intraday = _market({"A": _bars([(0.01, 0.0)] * 3)})
    rolled = replace(m, roll_events={"A": {}})  # contract prices, with no roll yet
    assert split.run_parts(_run(rolled, {"A": 1.0}), rolled, intraday) == [None] * 3


# The report


def _spy(steps):
    lines = _bars(steps)
    return split.by_date(market({"SPY": lines}, AT), split.sessions(lines, AT, None))


def test_the_alphas_are_the_intercepts_on_spy_s_same_part():
    r = random.Random(1)
    steps = [(r.gauss(0, 0.01), r.gauss(0, 0.01)) for _ in range(300)]
    planted = [(0.001 + 0.5 * a, -0.002 + 2.0 * b) for a, b in steps]
    m, intraday = _market({"A": _bars(planted)})
    out = split.report(_run(m, {"A": 1.0}), m, intraday, _spy(steps))
    assert out["overnight alpha, SPY"].value == pytest.approx(0.001, abs=1e-9)
    assert out["intraday alpha, SPY"].value == pytest.approx(-0.002, abs=1e-9)
    assert out["overnight alpha, SPY"].se < 1e-6


def test_the_alphas_need_spy_on_more_than_3_periods_and_take_up_to_n_minus_1_lags():
    steps = [(0.01, 0.0), (0.03, -0.01), (0.0, 0.02), (-0.02, 0.01), (0.01, 0.01), (0.0, 0.0)]
    m, intraday = _market({"A": _bars(steps)})
    run = _run(m, {"A": 1.0})
    assert "intraday alpha, SPY" not in split.report(run, m, intraday, _spy([(0.01, 0.01)] * 3))
    market = [(0.01, 0.01), (0.0, 0.02), (0.02, -0.01), (-0.01, 0.0)]
    out = split.report(run, m, intraday, _spy(market))
    fit = regression([a for a, _ in steps[:4]], [[a for a, _ in market]], 3)
    found = out["overnight alpha, SPY"]
    assert (found.value, found.se) == pytest.approx((fit[0].value, fit[0].se))


def test_a_run_that_fills_at_the_open_or_splits_once_has_no_report():
    m, intraday = _market({"A": _bars([(0.01, 0.0)] * 3)})
    assert split.report(_run(m, {"A": 1.0}), replace(m, fill=AT_OPEN), intraday, None) == {}
    one, i1 = _market({"A": _bars([(0.01, 0.0)])})
    assert split.report(_run(one, {"A": 1.0}), one, i1, None) == {}
    two, i2 = _market({"A": _bars([(0.01, 0.0)] * 2)})
    assert split.report(_run(two, {"A": 1.0}), two, i2, None)["overnight periods"].value == 2


def test_spy_s_parts_leave_out_a_date_with_no_open():
    lines = _bars([(0.01, 0.02)] * 3)
    del lines[2]["values"]["Open"]
    m, intraday = _market({"SPY": lines})
    days = split.by_date(m, intraday["SPY"])
    assert list(days) == [trading_date(m.times[1]), trading_date(m.times[3])]
    assert all(p == pytest.approx((0.01, 0.02)) for p in days.values())


def test_spy_s_dividend_falls_overnight():
    lines = _bars([(0.0, 0.0)] * 2)
    lines[2]["values"]["Dividends"] = 1.0  # on a close of 100
    m, intraday = _market({"SPY": lines})
    assert list(split.by_date(m, intraday["SPY"]).values())[1] == pytest.approx((0.01, 0.0))


def test_spy_s_parts_read_a_late_pull_through_its_dataset_s_back_fill_delay():
    data = Dataset("yahoo-finance", "Y", "D", "p", "https://example.org/", "free", ("daily",),
                   "free", "derived")  # fmt: skip
    yahoo = Source("yahoo-finance", "SPY")
    spy = Ticker("SPY", "SPY", "equities", "X", True, "USD", (yahoo,))
    reg = Registry({"yahoo-finance": data}, {"SPY": spy}, {}, {})
    late = [line | {"seen_at": "2030-01-01T00:00:00+00:00"} for line in _bars([(0.01, 0.02)] * 3)]
    now = datetime.fromisoformat(late[-1]["time"]) + timedelta(days=1, hours=1)
    assert len(split.spy_parts(reg, {yahoo: late}, now)) == 3  # public a day after each bar


def test_a_strategy_s_sessions_read_a_late_pull_through_its_back_fill_delay():
    data = Dataset("yahoo-finance", "Y", "D", "p", "https://example.org/", "free", ("daily",),
                   "free", "derived")  # fmt: skip
    yahoo = Source("yahoo-finance", "AAA")
    aaa = Ticker("AAA", "AAA", "equities", "X", True, "USD", (yahoo,))
    s = Strategy("s", "S", "D", "daily", "prelive", ("AAA",), ())
    reg = Registry({"yahoo-finance": data}, {"AAA": aaa}, {"s": s}, {})
    late = [line | {"seen_at": "2030-01-01T00:00:00+00:00"} for line in _bars([(0.01, 0.0)] * 3)]
    now = datetime.fromisoformat(late[-1]["time"]) + timedelta(days=1, hours=1)
    m = market({"AAA": late}, now, {"AAA": timedelta(days=1)})
    out = split.evaluated(reg, {yahoo: late}, s, _run(m, {"AAA": 1.0}), m, now)
    assert out["overnight periods"].value == 3


def test_spy_s_parts_come_from_its_records_and_need_spy_and_2_bars():
    reg, _ = _registry(["AAA", "SPY"])
    found = split.spy_parts(reg, {SPY: _bars([(0.01, 0.02)] * 2)}, AT)
    assert list(found.values()) == [pytest.approx((0.01, 0.02))] * 2
    assert split.spy_parts(reg, {SPY: _bars([])}, AT) is None
    assert split.spy_parts(reg, {}, AT) is None
    assert split.spy_parts(_registry(["AAA"])[0], {SPY: _bars([(0.01, 0.0)])}, AT) is None


# The harness


def test_the_harness_reads_spy_for_a_daily_strategy_only():
    reg, s = _registry(["AAA", "SPY"])
    assert harness_series(reg, s)[-1] == SPY
    assert SPY not in harness_series(reg, replace(s, horizon="hourly"))
    assert SPY not in harness_series(_registry(["AAA"])[0], s)


def test_a_daily_strategy_s_evaluation_reports_its_parts_and_an_hourly_one_s_does_not():
    reg, s = _registry(["AAA", "SPY"])
    records = {Source("prices", "AAA"): _bars([(0.002, -0.001)] * 60),
               SPY: _bars([(0.001, 0.0)] * 30 + [(0.0, 0.001)] * 30)}  # fmt: skip
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE))
    assert e.metrics["overnight mean"].value == pytest.approx(0.002)
    assert e.metrics["intraday mean"].value == pytest.approx(-0.001)
    assert "overnight alpha, SPY" in e.metrics
    m, _ = _market({"AAA": records[Source("prices", "AAA")]})
    run = _run(m, {"AAA": 1.0})
    assert split.evaluated(reg, records, replace(s, horizon="hourly"), run, m, AT) == {}
    assert split.evaluated(reg, records, s, run, m, AT)["overnight periods"].value == 60
