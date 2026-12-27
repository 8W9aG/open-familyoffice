"""Named strategy benchmarks and automatic main market competitors (#961)."""

# Reads data: units

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.costs.quotes import Spread
from open_familyoffice.data.markets import paydates
from open_familyoffice.data.markets.actions import DIVIDEND
from open_familyoffice.evaluation import benchmarks
from open_familyoffice.evaluation.harness import Settings, evaluate, market
from open_familyoffice.strategies import reads
from tests.test_futures_rolls import HOGS

FREE = CostModel("test", lambda *_a: 0.0, "https://example.org/", "2026-01-01", "direct")
AT = datetime(2026, 12, 1, tzinfo=UTC)


def _line(day: int, close: float, *, dividend: float = 0.0, volume: float | None = None) -> dict:
    """One stored daily bar at midnight UTC plus ``day`` days."""
    t = (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=day)).isoformat()
    values: dict[str, float] = {"Close": close, "High": close, "Low": close}
    if dividend:
        values[DIVIDEND] = dividend
    if volume is not None:
        values["Volume"] = volume
    return {"time": t, "seen_at": t, "values": values}


def _series(prices: list[float], *, start: int = 0, hour: int = 0) -> list[dict]:
    """Daily stored bars from ``prices``, optionally shifted by ``hour`` hours."""
    out = []
    for i, p in enumerate(prices):
        t = (datetime(2024, 1, 1, hour, tzinfo=UTC) + timedelta(days=start + i)).isoformat()
        out.append({"time": t, "seen_at": t, "values": {"Close": p, "High": p, "Low": p}})
    return out


def _reg(
    tickers: dict[str, str],
    *,
    benchmark: str | None = None,
    traded: tuple[str, ...] | None = None,
) -> tuple[units.Registry, units.Strategy]:
    """Build a minimal registry with tickers mapped to markets and one strategy."""
    ds = units.Dataset(
        "prices", "Prices", "D", "P", "https://example.org/", "free", ("daily",), "free", "raw"
    )
    tmap = {
        tid: units.Ticker(tid, tid, mkt, "X", True, "USD", (units.Source("prices", tid),))
        for tid, mkt in tickers.items()
    }
    strat_tickers = traded if traded is not None else tuple(tickers)
    strat = units.Strategy(
        "s", "S", "D", "daily", "prelive", strat_tickers, (), benchmark=benchmark
    )
    return units.Registry({"prices": ds}, tmap, {"s": strat}, {}), strat


def test_competitors_mapping_covers_every_decided_market():
    assert benchmarks.CASH == "cash"
    assert benchmarks.COMPETITORS == {
        "equities": "SPY",
        "real estate": "SPY",
        "crypto": "BTC-USD",
        "commodities": "GLD",
        "bonds": "AGG",
        "prediction markets": "cash",
        "sports betting": "cash",
        "fx": "cash",
    }
    reg = units.load()
    assert reg.tickers["AGG"].market == "bonds" and reg.tickers["AGG"].tradable
    assert reg.tickers["GLD"].market == "commodities" and reg.tickers["GLD"].tradable


@pytest.mark.parametrize(
    ("markets", "expected"),
    [
        ({"AAA": "equities", "BBB": "equities"}, "SPY"),
        ({"TLT": "bonds"}, "AGG"),
        ({"CL": "commodities"}, "GLD"),
        ({"ETH": "crypto"}, "BTC-USD"),
        ({"EURUSD": "fx"}, "cash"),
        ({"K1": "prediction markets"}, "cash"),
        ({"B1": "sports betting"}, "cash"),
        ({"EURUSD": "fx", "K1": "prediction markets"}, "cash"),
        ({"AAA": "equities", "TLT": "bonds"}, None),
        ({"ES": "futures"}, None),
        ({"AAA": "equities", "ES": "futures"}, None),
    ],
)
def test_competitor_resolves_single_market_and_returns_none_for_mixed(markets, expected):
    reg, strat = _reg(markets)
    assert benchmarks.competitor(reg, strat) == expected


def test_benchmark_tickers_and_reads_include_named_benchmark_and_competitor():
    reg, strat = _reg(
        {"AAA": "equities", "SPY": "equities", "AGG": "bonds"},
        benchmark="AGG",
        traded=("AAA",),
    )
    assert benchmarks.benchmark_tickers(reg, strat) == ["AGG", "SPY"]
    got = reads(reg, strat)
    assert got[:3] == [
        units.Source("prices", "AAA"),
        units.Source("prices", "AGG"),
        units.Source("prices", "SPY"),
    ]
    # Cash benchmark and own ticker are not duplicated.
    reg2, strat2 = _reg({"SPY": "equities"}, benchmark="cash", traded=("SPY",))
    assert benchmarks.benchmark_tickers(reg2, strat2) == []
    # Deduplicates when benchmark and competitor are the same ticker.
    reg3, strat3 = _reg({"AAA": "equities", "SPY": "equities"}, benchmark="SPY", traded=("AAA",))
    assert benchmarks.benchmark_tickers(reg3, strat3) == ["SPY"]


def test_hold_cash_returns_empty_targets():
    pol = benchmarks.hold_cash()
    assert pol(AT, {"SPY": 1.0}) == {}


def test_carry_onto_aligns_daily_and_intraday_point_in_time():
    # Daily bars with different UTC hours align by trading date and carry across gaps.
    raw = {
        datetime(2024, 1, 2, 4, tzinfo=UTC): 100.0,
        datetime(2024, 1, 4, 4, tzinfo=UTC): 110.0,
    }
    times = [
        datetime(2024, 1, 1, 5, tzinfo=UTC),
        datetime(2024, 1, 2, 5, tzinfo=UTC),
        datetime(2024, 1, 3, 5, tzinfo=UTC),
        datetime(2024, 1, 4, 5, tzinfo=UTC),
        datetime(2024, 1, 5, 5, tzinfo=UTC),
    ]
    carried = benchmarks._carry_onto(raw, times, use_day=True)
    assert carried == {times[1]: 100.0, times[2]: 100.0, times[3]: 110.0}
    # Intraday bars align by exact timestamp without look-ahead.
    h0 = datetime(2024, 1, 2, 10, tzinfo=UTC)
    h1 = datetime(2024, 1, 2, 11, tzinfo=UTC)
    h2 = datetime(2024, 1, 2, 12, tzinfo=UTC)
    raw_h = {h0: 50.0, h2: 55.0}
    assert benchmarks._carry_onto(raw_h, [h0, h1, h2], use_day=False) == {
        h0: 50.0,
        h1: 50.0,
        h2: 55.0,
    }


def test_aligned_market_handles_missing_short_dividends_volumes_and_pay_lags():
    reg, _ = _reg({"AAA": "equities", "SPY": "equities"}, traded=("AAA",))
    alpha = units.Source(paydates.DATASET, "SPY")
    spy = replace(
        reg.tickers["SPY"],
        sources=(*reg.tickers["SPY"].sources, alpha),
        spread=Spread(1.0, date(2020, 1, 1), "https://example.org/", date(2026, 1, 1)),
    )
    reg = replace(reg, tickers={**reg.tickers, "SPY": spy})
    aaa_lines = _series([100.0, 101.0, 102.0, 103.0], hour=5)
    m = replace(
        market({"AAA": aaa_lines}, AT),
        multipliers={"AAA": 50.0},
        rolls={"AAA": {date(2024, 1, 2)}},
        highs={"AAA": {}},
        lows={"AAA": {}},
    )
    settings = Settings(FREE)
    # Missing ticker or missing records returns None.
    assert benchmarks.aligned_market(reg, {}, "NOPE", m, AT, settings) is None
    assert benchmarks.aligned_market(reg, {}, "SPY", m, AT, settings) is None
    # No positive closes returns None; positive sub-1 closes are accepted.
    bad = {units.Source("prices", "SPY"): [_line(0, 0.0), _line(1, -1.0)]}
    assert benchmarks.aligned_market(reg, bad, "SPY", m, AT, settings) is None
    penny = {units.Source("prices", "SPY"): _series([0.5, 0.6, 0.7, 0.8], hour=4)}
    am_penny = benchmarks.aligned_market(reg, penny, "SPY", m, AT, settings)
    assert am_penny is not None and am_penny.closes["SPY"][m.times[0]] == 0.5
    # Daily closes stamped later in the day than m.times still match by trading date.
    late = {units.Source("prices", "SPY"): _series([300.0, 301.0, 302.0, 303.0], hour=6)}
    am_late = benchmarks.aligned_market(reg, late, "SPY", m, AT, settings)
    assert am_late is not None and am_late.closes["SPY"][m.times[0]] == 300.0
    # Fewer than 2 overlapping closes returns None.
    one = {units.Source("prices", "SPY"): _series([200.0, 201.0], start=3)}
    assert benchmarks.aligned_market(reg, one, "SPY", m, AT, settings) is None
    # Full alignment maps daily dividends, volumes, spreads, and pay lags onto m.times.
    spy_lines = [
        {"time": "2024-01-01T04:00:00+00:00", "seen_at": "2024-01-01T04:00:00+00:00",
         "values": {"Close": 200.0, "High": 200.0, "Low": 200.0, "Volume": 1000.0}},
        {"time": "2024-01-02T04:00:00+00:00", "seen_at": "2024-01-02T04:00:00+00:00",
         "values": {"Close": 202.0, "High": 202.0, "Low": 202.0, DIVIDEND: 1.0, "Volume": 1200.0}},
        {"time": "2024-01-03T04:00:00+00:00", "seen_at": "2024-01-03T04:00:00+00:00",
         "values": {"Close": 204.0, "High": 204.0, "Low": 204.0}},
        {"time": "2024-01-04T04:00:00+00:00", "seen_at": "2024-01-04T04:00:00+00:00",
         "values": {"Close": 206.0, "High": 206.0, "Low": 206.0}},
    ]  # fmt: skip
    recs = {
        units.Source("prices", "SPY"): spy_lines,
        alpha: [
            {
                "time": "2024-01-02T00:00:00+00:00",
                "seen_at": "2024-01-02T00:00:00+00:00",
                "values": {"Pay lag": 15.0},
            }
        ],
    }
    am = benchmarks.aligned_market(reg, recs, "SPY", m, AT, settings)
    assert am is not None
    assert am.times == m.times
    assert am.closes["SPY"][m.times[0]] == 200.0
    assert m.times[1] in am.dividends["SPY"] and am.dividends["SPY"][m.times[1]] > 0
    assert am.volumes["SPY"][m.times[1]] == 1200.0
    assert am.spreads["SPY"]["2024-01"] == pytest.approx(0.0001)
    assert am.pay_lags["SPY"] == {date(2024, 1, 2): 15.0}
    assert am.multipliers == {} and am.rolls == {} and am.highs == {} and am.lows == {}
    # A benchmark's fills pay its bars' own quotes too, at the strategy's times (#3296).
    assert am.bar_spreads == {"SPY": {}}
    quoting = [spy_lines[0] | {"values": spy_lines[0]["values"] | {"Spread": 0.4}}, *spy_lines[1:]]
    own = benchmarks.aligned_market(
        reg, recs | {units.Source("prices", "SPY"): quoting}, "SPY", m, AT, settings
    )
    assert own is not None and own.bar_spreads == {"SPY": {m.times[0]: pytest.approx(0.002)}}
    # That bar's volume is the dealer's own, so it caps no fill (#3910).
    assert m.times[0] in am.volumes["SPY"] and list(own.volumes["SPY"]) == [m.times[1]]
    # Ticker without pay-date source has empty pay_lags, and backfill delay is respected.
    yf_src = units.Source("yahoo-finance", "GLD")
    gld = units.Ticker("GLD", "GLD", "commodities", "X", True, "USD", (yf_src,))
    reg_yf = replace(reg, tickers={**reg.tickers, "GLD": gld})
    later_seen = [
        {
            "time": (datetime(2024, 1, 1 + i, 4, tzinfo=UTC)).isoformat(),
            "seen_at": (datetime(2025, 1, 1, tzinfo=UTC)).isoformat(),
            "values": {"Close": 180.0 + i, "High": 180.0 + i, "Low": 180.0 + i},
        }
        for i in range(4)
    ]
    am_yf = benchmarks.aligned_market(
        reg_yf, {yf_src: later_seen}, "GLD", m, datetime(2024, 2, 1, tzinfo=UTC), settings
    )
    assert am_yf is not None and am_yf.pay_lags == {}
    assert am_yf.closes["GLD"][m.times[0]] == 180.0
    # A dividend on a day outside m.times keeps its original timestamp rather than None.
    gap_div_time = datetime(2024, 1, 2, 4, tzinfo=UTC)
    m_gap = market({"AAA": [_line(0, 100.0), _line(2, 102.0), _line(3, 103.0)]}, AT)
    am_gap = benchmarks.aligned_market(reg, recs, "SPY", m_gap, AT, settings)
    assert am_gap is not None and gap_div_time in am_gap.dividends["SPY"]
    assert None not in am_gap.dividends["SPY"]


def test_a_benchmark_future_rolls_on_its_own_bars_not_on_the_strategy_s_times():
    reg, _ = _reg({"AAA": "equities", "HE": "futures"}, traded=("AAA",))
    hogs = replace(reg.tickers["HE"], contract=HOGS)
    reg = replace(reg, tickers={**reg.tickers, "HE": hogs})
    m = market({"AAA": _series([100.0] * 100, hour=5)}, AT)
    lines = {units.Source("prices", "HE"): _series([80.0] * 100, hour=4)}
    am = benchmarks.aligned_market(reg, lines, "HE", m, AT, Settings(FREE))
    assert am is not None
    rolls = am.roll_bars["HE"]
    assert rolls and {t.hour for t in rolls} == {4}  # its own stamps, not the strategy's 05:00
    assert am.rolls == {}  # so no estimated roll day is charged too


def test_evaluate_with_cash_benchmark_passes_a_market_neutral_strategy_and_warns_on_competitor():
    """A steady market-neutral strategy beats cash even while lagging a soaring SPY (#961)."""
    reg, strat = _reg(
        {"AAA": "equities", "SPY": "equities"},
        benchmark="cash",
        traded=("AAA",),
    )
    rng = random.Random(7)
    n = 240  # 8 months: the excess check's monthly test needs at least 6 (#3583)
    # AAA rises steadily (+0.3%/day) with low noise; SPY rises much faster (+1.0%/day).
    aaa, spy = [100.0], [100.0]
    for _ in range(n):
        aaa.append(aaa[-1] * (1 + 0.003 + rng.gauss(0, 0.001)))
        spy.append(spy[-1] * (1 + 0.010 + rng.gauss(0, 0.002)))
    bills = [
        {
            "time": (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat(),
            "seen_at": (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat(),
            "values": {"value": 3.65},  # ~0.01%/day
        }
        for i in range(n + 1)
    ]
    recs = {
        units.Source("prices", "AAA"): _series(aaa),
        units.Source("prices", "SPY"): _series(spy),
        cash.RISK_FREE: bills,
    }
    res = evaluate(reg, recs, strat, lambda _d, _n: {"AAA": 0.5}, AT, Settings(FREE, seed=1))
    # Beats named benchmark (cash) -> paper trade!
    assert res.verdict == "paper trade"
    assert res.metrics["excess after tax"].value > 0
    # Main competitor (SPY) soared faster -> competitor check fails, non-gating!
    comp_check = next(c for c in res.checks if c.name == "competitor")
    assert comp_check.passed is False
    assert "a warning that doesn't change the verdict (#961)" in comp_check.reason
    assert "SPY" in comp_check.reason
    assert res.metrics["excess over competitor"].value < 0
    # Benchmark column in series is cash (~0.01%/day), not AAA or SPY.
    assert math.isclose(res.series[0][2], 0.0001, rel_tol=0.05)


def test_evaluate_with_named_ticker_benchmark_uses_that_ticker_and_reuses_competitor():
    """Naming SPY as benchmark judges excess and StepM against SPY and reports SPY competitor."""
    reg, strat = _reg(
        {"AAA": "equities", "SPY": "equities"},
        benchmark="SPY",
        traded=("AAA",),
    )
    rng = random.Random(9)
    n = 80
    aaa, spy = [100.0], [100.0]
    for _ in range(n):
        aaa.append(aaa[-1] * (1 + 0.005 + rng.gauss(0, 0.002)))
        spy.append(spy[-1] * (1 + 0.001 + rng.gauss(0, 0.002)))
    recs = {
        units.Source("prices", "AAA"): _series(aaa),
        units.Source("prices", "SPY"): _series(spy),
    }
    res = evaluate(reg, recs, strat, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE, seed=1))
    assert res.metrics["excess after tax"].value == pytest.approx(
        res.metrics["excess over competitor"].value
    )
    comp = next(c for c in res.checks if c.name == "competitor")
    assert comp.passed is True and "SPY" in comp.reason


def test_a_named_benchmark_that_lists_late_is_cash_then_all_of_that_ticker():
    # TLT lists on day 5. Its first bar is too thin for the whole buy. 10% of 50 shares is 5
    # shares, about half the capital. The benchmark is cash before day 5. The rest of the buy
    # trades at the next bar, so it holds only TLT from then on (#1414).
    reg, strat = _reg({"TLT": "bonds", "SPY": "equities"}, benchmark="TLT")
    tlt = [100.0 * 1.01**i for i in range(10)]
    recs = {
        units.Source("prices", "SPY"): _series([100.0] * 15),
        units.Source("prices", "TLT"): [
            _line(5 + i, p, volume=50.0 if i == 0 else 1e6) for i, p in enumerate(tlt)
        ],
    }
    res = evaluate(reg, recs, strat, lambda _d, _n: {"SPY": 1.0}, AT,
                   Settings(FREE, capital=1000.0))  # fmt: skip
    held = [b for _t, _r, b in res.series]
    assert held[:5] == [0.0] * 5  # cash, with no bill rate
    assert held[5] == pytest.approx(0.005)  # half of the period's 1%: the buy was cut
    assert held[6:] == [pytest.approx(0.01)] * 8  # all of TLT once the rest is bought


def test_evaluate_with_named_benchmark_in_universe_and_missing_benchmark_raises():
    # Benchmark is one of the strategy's own tickers (reuses m directly).
    reg, strat = _reg(
        {"AAA": "equities", "BBB": "equities"},
        benchmark="BBB",
        traded=("AAA", "BBB"),
    )
    recs = {
        units.Source("prices", "AAA"): _series([100.0, 102.0, 105.0, 108.0]),
        units.Source("prices", "BBB"): _series([100.0, 101.0, 101.5, 102.0]),
    }
    res = evaluate(reg, recs, strat, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE))
    assert res.metrics["excess after tax"].value > 0
    # Competitor (SPY) not in registry -> omitted cleanly.
    assert "excess over competitor" not in res.metrics
    assert not any(c.name == "competitor" for c in res.checks)
    # Named external benchmark missing from records raises ValueError.
    reg_miss, strat_miss = _reg(
        {"AAA": "equities", "SPY": "equities"},
        benchmark="SPY",
        traded=("AAA",),
    )
    with pytest.raises(ValueError, match="benchmark 'SPY' has fewer than 2 closes"):
        evaluate(
            reg_miss,
            {units.Source("prices", "AAA"): _series([100.0, 101.0, 102.0])},
            strat_miss,
            lambda _d, _n: {"AAA": 1.0},
            AT,
            Settings(FREE),
        )


def test_evaluate_reuses_buy_and_hold_when_strategy_trades_its_own_competitor_and_cash_market():
    # Single-ticker SPY strategy with default benchmark reuses buy-and-hold as SPY competitor.
    reg, strat = _reg({"SPY": "equities"}, traded=("SPY",))
    recs = {units.Source("prices", "SPY"): _series([100.0, 101.0, 103.0, 102.0])}
    res = evaluate(reg, recs, strat, lambda _d, _n: {"SPY": 1.0}, AT, Settings(FREE))
    assert res.metrics["excess over competitor"].value == pytest.approx(0.0, abs=1e-12)
    # FX strategy with default benchmark automatically compares against cash competitor.
    reg_fx, strat_fx = _reg({"EURUSD": "fx"}, traded=("EURUSD",))
    recs_fx = {units.Source("prices", "EURUSD"): _series([1.00, 1.02, 1.04, 1.06])}
    res_fx = evaluate(reg_fx, recs_fx, strat_fx, lambda _d, _n: {"EURUSD": 1.0}, AT, Settings(FREE))
    comp_fx = next(c for c in res_fx.checks if c.name == "competitor")
    assert comp_fx.passed is True and "cash" in comp_fx.reason
    # Mixed-market strategy has no single market competitor.
    reg_mix, strat_mix = _reg({"AAA": "equities", "TLT": "bonds"}, traded=("AAA", "TLT"))
    recs_mix = {
        units.Source("prices", "AAA"): _series([100.0, 101.0, 102.0, 104.0]),
        units.Source("prices", "TLT"): _series([100.0, 100.5, 101.0, 101.2]),
    }
    res_mix = evaluate(
        reg_mix, recs_mix, strat_mix, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE)
    )
    assert not any(c.name == "competitor" for c in res_mix.checks)


def test_evaluate_sets_cash_benchmark_flag_only_for_cash_benchmark(monkeypatch):
    import open_familyoffice.phases.reference as harness

    seen: list[bool] = []
    real_judge = harness.judge

    def spy(case):
        seen.append(case.cash_benchmark)
        return real_judge(case)

    monkeypatch.setattr(harness, "judge", spy)
    recs = {
        units.Source("prices", "AAA"): _series([100.0, 101.0, 103.0, 102.0]),
        units.Source("prices", "SPY"): _series([200.0, 201.0, 202.0, 204.0]),
    }
    for bench in ("cash", "SPY", None):
        reg, strat = _reg({"AAA": "equities", "SPY": "equities"}, benchmark=bench, traded=("AAA",))
        evaluate(reg, recs, strat, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE))
    assert seen == [True, False, False]


def test_aligned_market_carries_hourly_closes_onto_daily_times_by_time_not_date():
    reg, _ = _reg({"AAA": "equities", "SPY": "equities"}, traded=("AAA",))
    m = market({"AAA": _series([100.0, 101.0, 102.0, 103.0], hour=5)}, AT)
    hourly = []  # two hourly closes a day, after each day's daily time
    for day in range(4):
        for hour, close in ((15, 10.0 + day), (20, 20.0 + day)):
            t = datetime(2024, 1, 1 + day, hour, tzinfo=UTC).isoformat()
            hourly.append({"time": t, "seen_at": t, "values": {"Close": close}})
    found = benchmarks.aligned_market(reg, {units.Source("prices", "SPY"): hourly}, "SPY", m, AT,
                                      Settings(FREE))  # fmt: skip
    assert found is not None
    # At 05:00 a day's own closes are still to come, so it holds the day before's last close.
    assert [found.closes["SPY"].get(t) for t in m.times] == [None, 20.0, 21.0, 22.0]


def _dividend_spy_records(
    days: int = 120, growth: float = 0.002
) -> tuple[units.Registry, units.Strategy, dict]:
    """Synthetic SPY with dividends and a 10-day pay lag, so buy-and-hold drifts (#1903)."""
    reg, strat = _reg({"SPY": "equities"}, traded=("SPY",))
    pay_src = units.Source(paydates.DATASET, "SPY")
    spy = replace(reg.tickers["SPY"], sources=(*reg.tickers["SPY"].sources, pay_src))
    av = replace(reg.datasets["prices"], id=paydates.DATASET)
    reg = replace(reg, datasets={**reg.datasets, paydates.DATASET: av},
                  tickers={**reg.tickers, "SPY": spy})  # fmt: skip
    bars, lags = [], []
    price = 100.0
    for d in range(days):
        div = 0.0
        if d > 0 and d % 20 == 0:
            div = price * 0.03  # 3% dividend paid 10 days later into cash
            t = (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d)).isoformat()
            lags.append({"time": t, "seen_at": t, "values": {paydates.PAY_LAG: 10.0}})
        bars.append(_line(d, price, dividend=div))
        price *= 1 + growth
    return reg, strat, {units.Source("prices", "SPY"): bars, pay_src: lags}


def test_constant_weight_one_spy_has_zero_excess_over_new_primary_benchmark():
    from open_familyoffice.evaluation.harness import (
        CAPITAL,
        benchmark_runs,
        simulate,
        strategy_market,
    )
    from open_familyoffice.evaluation.one_over_n import total_return

    reg, strat, recs = _dividend_spy_records(days=120, growth=0.002)
    m = strategy_market(reg, recs, strat, AT, Settings(FREE))
    hold = simulate(m, benchmarks.buy_and_hold(["SPY"], m), FREE, CAPITAL)
    rebalanced = simulate(m, benchmarks.reset(["SPY"], m, "daily"), FREE, CAPITAL)
    # Buy-and-hold leaves paid dividends in cash so its weight falls below 1 and it trails reset.
    assert hold.held[-1]["SPY"] < 0.90
    expected_hold = math.prod(1 + r for r in hold.returns) - 1
    assert total_return(hold) == pytest.approx(expected_hold)
    assert total_return(rebalanced) > total_return(hold)
    runs = benchmark_runs(m, ["SPY"], FREE, CAPITAL, "daily")
    assert runs == [rebalanced, hold]
    assert runs.check.name == "benchmark" and runs.check.passed is True
    assert "reset (daily)" in runs.check.reason
    assert f"buy and hold {total_return(hold):+.1%}" in runs.check.reason
    assert f"reset daily {total_return(rebalanced):+.1%}" in runs.check.reason
    # SPY at constant weight 1 reset daily earns ~0 mean excess before costs over primary benchmark.
    res = evaluate(reg, recs, strat, lambda _d, _n: {"SPY": 1.0}, AT, Settings(FREE, seed=1))
    assert res.verdict != "paper trade"
    assert res.metrics["excess after tax"].value == pytest.approx(0.0, abs=1e-12)
    check = next(c for c in res.checks if c.name == "benchmark")
    assert check == runs.check


def test_harder_of_two_picks_buy_and_hold_when_it_beats_reset_or_ties():
    from open_familyoffice.evaluation import one_over_n
    from open_familyoffice.evaluation.harness import (
        CAPITAL,
        benchmark_runs,
        simulate,
        strategy_market,
    )
    from open_familyoffice.evaluation.one_over_n import total_return

    # Falling dividend payer: keeping dividends in cash beats reinvesting them.
    reg, strat, recs = _dividend_spy_records(days=120, growth=-0.003)
    m = strategy_market(reg, recs, strat, AT, Settings(FREE))
    hold = simulate(m, benchmarks.buy_and_hold(["SPY"], m), FREE, CAPITAL)
    rebalanced = simulate(m, benchmarks.reset(["SPY"], m, "daily"), FREE, CAPITAL)
    assert total_return(hold) > total_return(rebalanced)
    runs = benchmark_runs(m, ["SPY"], FREE, CAPITAL, "daily")
    assert runs == [hold, rebalanced]
    assert "the verdict read buy and hold (" in runs.check.reason

    # Exact tie (no dividends, 1 ticker): buy and hold stays primary.
    flat_m = market({"A": [_line(d, 100.0 + d) for d in range(5)]}, AT)
    tied = one_over_n.pair_runs(flat_m, ["A"], FREE, CAPITAL)
    assert tied == benchmark_runs(flat_m, ["A"], FREE, CAPITAL)
    assert "the verdict read buy and hold (" in tied.check.reason
    assert "reset daily" in tied.check.reason


def test_the_reset_benchmark_shares_the_book_among_the_tickers_listed_then():
    from open_familyoffice.evaluation import one_over_n
    from open_familyoffice.evaluation.harness import CAPITAL, simulate

    # B lists on day 3. Until then A holds the whole book, which only the market can tell.
    m = market({"A": [_line(d, 100.0 + d) for d in range(8)],
                "B": [_line(d, 50.0 + d % 2) for d in range(3, 8)]}, AT)  # fmt: skip
    want = simulate(m, one_over_n.reset(["A", "B"], m), FREE, CAPITAL)
    assert want != simulate(m, one_over_n.reset(["A", "B"]), FREE, CAPITAL)
    assert want in one_over_n.pair_runs(m, ["A", "B"], FREE, CAPITAL)[:2]


def test_reset_policy_respects_horizon_charges_costs_and_shares_again_at_a_listing():
    from open_familyoffice.evaluation.harness import CAPITAL, Market, simulate

    # 30 and 31 Jan, then 1 and 2 Feb: monthly reset acts on 1 Feb only.
    times = [
        datetime(2024, 1, 30, tzinfo=UTC),
        datetime(2024, 1, 31, tzinfo=UTC),
        datetime(2024, 2, 1, tzinfo=UTC),
        datetime(2024, 2, 2, tzinfo=UTC),
    ]
    closes = {
        "A": {t: 100.0 * (1.2**i) for i, t in enumerate(times)},
        "B": dict.fromkeys(times, 100.0),
        "LATE": {t: 50.0 for t in times[2:]},  # lists on 1 Feb: shares again then (#1422)
    }
    m = Market(times, closes, {k: {} for k in closes}, {k: {} for k in closes})
    fee = CostModel("flat", lambda *_a: 5.0, "https://example.org/", "2026-01-01", "direct")
    monthly = simulate(m, benchmarks.reset(["A", "B", "LATE"], m, "monthly"), fee, CAPITAL)
    # Day 0 buys A and B (2 fills). Day 1 drifts (no reset). Day 2 (1 Feb) resets, and LATE
    # lists then: A, B and LATE get a third each (3 fills).
    assert monthly.held[0] == pytest.approx({"A": 0.5, "B": 0.5})
    assert monthly.held[1]["A"] > 0.5 and monthly.held[1]["B"] < 0.5
    assert monthly.held[2] == pytest.approx(dict.fromkeys(["A", "B", "LATE"], 1 / 3))
    assert len(monthly.trades) == 5 and monthly.costs == pytest.approx(25.0)
    # Without a market argument, reset shares equally among all passed tickers.
    assert benchmarks.reset(["A", "B"])(times[0], {}) == {"A": 0.5, "B": 0.5}


def test_named_ticker_benchmark_gets_pair_and_check_while_cash_stays_single():
    reg, strat, recs = _dividend_spy_records(days=60, growth=0.002)
    aaa = units.Ticker("AAA", "AAA", "equities", "X", True, "USD", (units.Source("prices", "AAA"),))
    reg = replace(reg, tickers={**reg.tickers, "AAA": aaa})
    recs[units.Source("prices", "AAA")] = _series([100.0 * (1.001**d) for d in range(60)])

    named = replace(strat, tickers=("AAA",), benchmark="SPY")
    res_named = evaluate(reg, recs, named, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE, seed=1))
    check = next(c for c in res_named.checks if c.name == "benchmark")
    assert check.passed is True and "reset (daily)" in check.reason
    assert "1/N: a year" not in res_named.metrics
    assert not any(c.name == "benchmark tickers" for c in res_named.checks)
    # Competitor (SPY) matches the named benchmark (SPY), so excess matches primary benchmark.
    assert res_named.metrics["excess over competitor"].value == pytest.approx(
        res_named.metrics["excess after tax"].value
    )

    cash_strat = replace(strat, tickers=("AAA",), benchmark="cash")
    res_cash = evaluate(
        reg, recs, cash_strat, lambda _d, _n: {"AAA": 1.0}, AT, Settings(FREE, seed=1)
    )
    assert not any(c.name == "benchmark" for c in res_cash.checks)
    # Competitor is still SPY, simulated through _single_run (harder of buy-and-hold and reset).
    assert res_cash.metrics["excess over competitor"].value == pytest.approx(
        res_named.metrics["excess over competitor"].value
    )


def test_ticker_runs_passes_bar_horizon_to_aligned_market(monkeypatch):
    reg, strat = _reg({"AAA": "equities", "SPY": "equities"}, benchmark="SPY", traded=("AAA",))
    strat = replace(strat, horizon="hourly")
    m = market({"AAA": _series([100.0, 101.0, 102.0])}, AT)
    seen: list[str] = []

    def spy_align(r, recs, ticker, mkt, at, settings, bars="daily"):
        seen.append(bars)

    monkeypatch.setattr(benchmarks, "aligned_market", spy_align)
    assert benchmarks._ticker_runs(reg, {}, "SPY", m, AT, Settings(FREE), "hourly") is None
    assert seen == ["hourly"]


def test_rolling_volatility_forces_exact_zero_on_a_flat_window_among_varying_windows():
    from open_familyoffice.evaluation.harness import Market

    # Three identical returns give std ~1.36e-16 without the axis=1 guard.
    # A trailing 0% return gives the full 2D window matrix non-zero ptp.
    times = [datetime(2024, 1, 1 + i, tzinfo=UTC) for i in range(5)]
    closes = {"A": dict.fromkeys(times, 100.0)}
    divs = {"A": {times[1]: 68.0, times[2]: 68.0, times[3]: 68.0}}
    m = Market(times, closes, divs, {"A": {}})
    _steps, full_stds = benchmarks._rolling_volatility(["A"], m, 3)
    assert full_stds["A"][0] == 0.0
    assert full_stds["A"][1] > 0.0
