"""Named strategy benchmarks and automatic main market competitors (#961)."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import benchmarks, cash, paydates, twin_benchmark, units
from open_familyoffice.actions import DIVIDEND
from open_familyoffice.costs import CostModel
from open_familyoffice.harness import Market, Settings, evaluate, market
from open_familyoffice.quotes import Spread
from open_familyoffice.strategies import reads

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


def test_evaluate_with_cash_benchmark_passes_a_market_neutral_strategy_and_warns_on_competitor():
    """A steady market-neutral strategy beats cash even while lagging a soaring SPY (#961)."""
    reg, strat = _reg(
        {"AAA": "equities", "SPY": "equities"},
        benchmark="cash",
        traded=("AAA",),
    )
    rng = random.Random(7)
    n = 120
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
    import open_familyoffice.harness as harness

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


# The harder of buy and hold and its reset at the horizon (#1903)


def _paying(days: int = 30) -> Market:
    """One ticker that rises 0.1% a day and pays about 1% each fifth day, two days after ex."""
    lines = [_line(d, 100.0 * 1.001**d, dividend=1.0 if d and d % 5 == 0 else 0.0)
             for d in range(days)]  # fmt: skip
    m = market({"A": lines}, AT)
    paid = {t.date(): 2.0 for t in m.dividends["A"]}  # each pay date is known
    return replace(m, pay_lags={"A": paid})


def test_a_fully_invested_strategy_has_no_excess_over_the_reset_benchmark():
    from open_familyoffice.harness import benchmark_runs, simulate

    m = _paying()
    hold, again = benchmark_runs(m, ["A"], FREE, 1000.0, "daily")
    run = simulate(m, lambda _now, _w: {"A": 1.0}, FREE, 1000.0, "daily")  # a weight of 1
    # Buy and hold leaves each dividend in cash, so a weight of 1 reset each day beats it.
    assert sum(r - b for r, b in zip(run.returns, hold.returns, strict=True)) > 0.001
    assert twin_benchmark.primary([hold, again]) is again  # the reset reinvests, so it is harder
    excess = [r - b for r, b in zip(run.returns, again.returns, strict=True)]
    assert sum(excess) / len(excess) == pytest.approx(0.0, abs=1e-12)


def test_buy_and_hold_is_the_primary_when_it_returns_more():
    from open_familyoffice.harness import benchmark_runs

    up = [_line(d, 100.0 * 1.02**d) for d in range(20)]
    down = [_line(d, 100.0 * 0.98**d) for d in range(20)]
    m = market({"A": up, "B": down}, AT)
    hold, again, _even = runs = benchmark_runs(m, ["A", "B"], FREE, 1000.0, "daily")
    # Resetting sells the winner each day, so buy and hold, which lets it grow, returns more.
    assert math.prod(1 + r for r in hold.returns) > math.prod(1 + r for r in again.returns)
    assert twin_benchmark.primary(runs) is hold
    (check,) = twin_benchmark.reset_check(runs)
    assert check.name == "benchmark" and check.passed
    assert "(#1903): the verdict reads buy and hold, the harder benchmark" in check.reason
    assert twin_benchmark.primary(runs[:1]) is hold and twin_benchmark.reset_check(runs[:1]) == ()


def test_the_check_names_the_reset_when_it_is_the_primary():
    from open_familyoffice.harness import benchmark_runs

    runs = benchmark_runs(_paying(), ["A"], FREE, 1000.0, "daily")
    (check,) = twin_benchmark.reset_check(runs)
    total = [math.prod(1 + r for r in run.returns) - 1 for run in runs]
    assert check.reason.endswith(
        "the verdict reads buy and hold reset at the horizon, the harder benchmark. Buy and "
        f"hold returns {total[0]:.2%} in total, and reset at the horizon {total[1]:.2%}"
    )


def test_the_reset_keeps_the_start_s_weights_whatever_drifted():
    m = _paying()
    policy = twin_benchmark.reset(["A", "B"])  # no market: every ticker
    assert policy(m.times[0], {}) == {"A": 0.5, "B": 0.5}
    assert policy(m.times[1], {"A": 0.9}) == {"A": 0.5, "B": 0.5}
