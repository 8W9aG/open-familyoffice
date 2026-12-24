"""Every run's market carries the pairs' carry and the tickers' own fee venues (#1347).

The tests name ``open_familyoffice.portfolios``, ``open_familyoffice.evaluation.benchmarks`` and
``open_familyoffice.evaluation.harness``: the places that build a run's market.
"""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

from open_familyoffice.evaluation import benchmarks
from open_familyoffice.evaluation.harness import Market, Settings, simulate
from open_familyoffice.portfolios import evaluate_portfolio
from open_familyoffice.units import Holding, Portfolio
from tests.test_fxcarry import GAP, SPOT, _registry
from tests.test_harness import AT, FREE, T0


def _pair_world():
    """A registry whose one strategy holds the pair, in a portfolio of that strategy."""
    reg = _registry()
    reg.tickers["PAIR"].tradable = True
    p = Portfolio("p", "P", "D", "prelive", (Holding("s", 1.0),), ["PAIR"])
    reg = replace(reg, portfolios={"p": p})
    times = [T0 + timedelta(days=i) for i in range(30)]
    spot = [{"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
             "values": {"Close": 100.0 + i % 3}} for i, t in enumerate(times)]  # fmt: skip
    return reg, p, {SPOT: spot, **GAP}


def test_a_portfolio_holding_a_pair_earns_its_carry_and_reports_the_check():
    reg, p, records = _pair_world()
    e = evaluate_portfolio(reg, records, p, {"s": lambda _d, _n: {"PAIR": 1.0}}, AT,
                           Settings(FREE))  # fmt: skip
    (check,) = [c for c in e.checks if c.name == "FX carry"]
    assert check.passed  # its rates were read from the records, so every period has carry


def test_the_benchmark_market_keeps_the_ticker_s_currency_and_fee_venue():
    reg, _p, records = _pair_world()
    pair = replace(reg.tickers["PAIR"], fees="coinbase-advanced-us")
    reg = replace(reg, tickers={**reg.tickers, "PAIR": pair})
    times = [T0 + timedelta(days=i) for i in range(30)]
    m = Market(times, {}, {}, {})
    aligned = benchmarks.aligned_market(reg, records, "PAIR", m, AT, Settings(FREE))
    assert aligned is not None
    assert aligned.dividend_sources == {"PAIR": ""}  # a JPY pair: no source, so gross
    assert aligned.fees == {"PAIR": "coinbase-advanced-us"}
    assert "PAIR" in aligned.carry


def test_a_futures_close_of_exactly_zero_holds_the_position_and_sizes_no_fill():
    times = [datetime(2020, 4, 20, tzinfo=UTC) + timedelta(days=d) for d in range(3)]
    closes = {"CL": {times[0]: 0.0, times[1]: 10.0, times[2]: 11.0}}
    m = Market(times, closes, {"CL": {}}, {"CL": {}})
    run = simulate(m, lambda _n, _d: {"CL": 0.5}, FREE, 100_000.0)
    assert run.trades[0].day == times[1].date()  # nothing traded at the close of 0
