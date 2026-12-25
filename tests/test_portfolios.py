"""Portfolios of strategies through the harness (#299).

A portfolio's record also tests `open_familyoffice.evaluation.harness_checks.with_checks` and its
checks, in order. The default gross cap is 1, so no record has a check of a higher cap.
"""

# Reads data: units

import math
import random
import statistics
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest
from click.testing import CliRunner
from labinacan.progress import Progress

from open_familyoffice import cli
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.quotes import Spread
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.actions import known_at
from open_familyoffice.evaluation import betas, verdict
from open_familyoffice.evaluation import in_market as im
from open_familyoffice.evaluation.harness import Settings, benchmark_runs, market, simulate
from open_familyoffice.evaluation.stats import metrics
from open_familyoffice.phases import paced
from open_familyoffice.phases.paced import Paced
from open_familyoffice.portfolios import (
    STAGES,
    combined,
    contributions,
    evaluate_portfolio,
    in_force,
    portfolio_market,
    weight,
)
from open_familyoffice.storage import bad_prints as prints
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker
from tests.test_cash import _rate
from tests.test_harness import AT, FLAT, FREE, _walk


def _world(weights=(0.6, 0.4), second=("BBB",)):
    data = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",), "free",
                   "derived")  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "X", True, "USD", (Source("prices", t),))
               for t in ("AAA", "BBB")}  # fmt: skip
    a = Strategy("a", "A", "D", "daily", "prelive", ("AAA",), ())
    b = Strategy("b", "B", "D", "daily", "prelive", tuple(second), ())
    holdings = (Holding("a", weights[0]), Holding("b", weights[1]))
    p = Portfolio("p", "P", "D", "prelive", holdings, ["AAA", *second])
    reg = Registry({"prices": data}, tickers, {"a": a, "b": b}, {"p": p})
    records = {Source("prices", t): _walk(120, seed=i) for i, t in enumerate(("AAA", "BBB"))}
    return reg, p, records


TARGETS = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"BBB": 1.0}}


def test_the_combined_policy_sums_each_strategys_targets_times_its_weight():
    reg, p, records = _world()
    policy = combined(reg, p, records, TARGETS)
    assert policy(AT, {}) == {"AAA": pytest.approx(0.6), "BBB": pytest.approx(0.4)}


def test_a_holding_without_a_weight_gets_an_equal_share():
    reg, p, records = _world(weights=(None, None))
    assert weight(p, p.holdings[0]) == 0.5
    assert combined(reg, p, records, TARGETS)(AT, {}) == {"AAA": 0.5, "BBB": 0.5}
    mixed = Portfolio("m", "M", "D", "prelive", (Holding("a", 0.9), Holding("b", None)))
    assert [weight(mixed, h) for h in mixed.holdings] == [0.9, 0.5]


def test_opposite_strategies_net_out_and_pay_no_costs():
    reg, p, records = _world(weights=(0.5, 0.5), second=("AAA",))
    targets = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"AAA": -1.0}}
    policy = combined(reg, p, records, targets)
    assert policy(AT, {}) == {"AAA": 0.0}
    m = market({"AAA": records[Source("prices", "AAA")]}, AT, {"AAA": None})
    run = simulate(m, policy, FLAT, 100_000.0)
    assert run.costs == 0.0 and not run.trades


def test_a_portfolio_is_judged_with_each_holdings_contribution():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert (e.kind, e.unit, e.trials) == ("portfolios", "p", 1)
    assert e.checks[0].passed  # the oracle saw no future through a sound feed
    names = [c.name for c in e.checks]
    assert names[-6:-2] == ["tax", "survivorship", "regulated venues", "crisis windows"]
    assert names[-2:] == ["trading speed", "benchmark"]
    portfolio_mean = statistics.fmean(r for _t, r, _b in e.series)
    returns = e.metrics["contribution a return"].value + e.metrics["contribution b return"].value
    assert returns == pytest.approx(portfolio_mean, rel=0.05)
    risks = e.metrics["contribution a risk"].value + e.metrics["contribution b risk"].value
    assert risks == pytest.approx(1.0, rel=0.05)
    assert e.metrics["max gross exposure"].value == pytest.approx(1.0)  # the stress report
    assert e.metrics["turnover"].value > 0 and e.metrics["costs"].value > 0  # the spread


def test_a_portfolios_in_market_figures_pair_it_with_its_first_benchmark():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    returns, base = [r for _t, r, _b in e.series], [b for _t, _r, b in e.series]
    assert e.metrics[im.IN_PERIODS].value == len(returns)  # always held, so every period
    want = im.in_market(returns, base, [1.0] * len(returns), e.bills)
    assert e.metrics[im.IN_BENCH_RETURN].value == pytest.approx(want[im.IN_BENCH_RETURN].value)


def test_a_portfolio_skips_a_bad_print_as_its_strategies_do():
    reg, p, records = _world()
    lines = records[Source("prices", "AAA")]
    bad = {
        **lines[60],
        "values": {**lines[60]["values"], "Close": lines[59]["values"]["Close"] * 3},
    }
    spiked = {**records, Source("prices", "AAA"): [*lines[:60], bad, *lines[61:]]}
    e = evaluate_portfolio(reg, spiked, p, TARGETS, AT, Settings(FREE))
    (check,) = [c for c in e.checks if c.name == "bad print"]
    assert check.reason == prints.checks({"AAA": [datetime.fromisoformat(bad["time"])]})[0].reason
    assert max(r for _t, r, _b in e.series) < 0.5  # no +200% day


@pytest.mark.parametrize("member", [False, True])
def test_a_portfolio_warns_of_survivorship_only_when_a_holding_chooses_its_universe(member):
    reg, p, records = _world()
    reg.datasets["prices"] = replace(reg.datasets["prices"], survivorship="biased")
    if member:  # b holds BBB only while it is an S&P 100 member, and the index has 100 (#1058)
        reg.datasets["index-history"] = replace(reg.datasets["prices"], survivorship="free")
        reg.tickers["BBB"] = replace(
            reg.tickers["BBB"],
            sources=(*reg.tickers["BBB"].sources, Source("index-history", "BBB")),
        )
        records = {
            **records,
            Source("index-history", "sp100.BBB"): [
                {
                    "time": "2019-01-01T00:00:00+00:00",
                    "seen_at": "2019-01-01T00:00:00+00:00",
                    "values": {"member": 1.0},
                }
            ],
        }
        when = {"gt": {"a": {"member": {"index": "sp100"}}, "b": {"value": {"name": "zero"}}}}
        reg.strategies["b"] = replace(
            reg.strategies["b"],
            parameters={"zero": 0},
            rule={
                "score": {"price": {}},
                "when": when,
                "sizing": {"weights": "equal", "side": "long"},
            },
        )
    c = next(c for c in evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE)).checks
             if c.name == "survivorship")  # fmt: skip
    assert c.passed is not member
    assert ("only 1 of the S&P 100's about 100 members" in c.reason) is member


def test_a_portfolio_earns_the_bill_rate_and_reports_its_betas():
    reg, p, records = _world()
    start = datetime(2020, 1, 1, tzinfo=UTC)
    rates = [_rate(d - 1, 5.0, start + timedelta(days=d)) for d in range(150)]
    e = evaluate_portfolio(reg, {**records, RISK_FREE: rates}, p, TARGETS, AT, Settings(FREE))
    without = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert next(c for c in e.checks if c.name == "risk-free rate").passed
    assert not next(c for c in without.checks if c.name == "risk-free rate").passed
    assert "beta, benchmark" in e.metrics  # #593, on the portfolio's own benchmark
    assert len(e.bills) == len(e.series) and max(e.bills) > 0  # kept for its ratios (#1348)
    over = [r - b for (_t, r, _m), b in zip(e.series, e.bills, strict=True)]
    assert e.metrics["psr"].value == pytest.approx(metrics.psr(over))  # over the bills (#1562)


def test_a_leaky_feed_rejects_the_portfolio():
    reg, p, records = _world()

    def leaky(lines, _t, _delay):  # a bug that hands over every bar, the future too
        return [Bar(b.time.isoformat(), b.values) for b in known_at(lines, AT)]

    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE, feed=leaky))
    assert not e.checks[0].passed and e.verdict == "rejected"


def test_a_flat_portfolio_gives_each_holding_no_risk_share():
    out = contributions({"a": (0.01, 0.03)}, {"a": (0.5, 0.5)}, (0.02, 0.02))
    assert out["contribution a risk"].value == 0.0
    assert out["contribution a return"].value == pytest.approx(0.01)


def test_a_contribution_takes_the_weight_in_force_in_each_period():
    a, b = (0.02, -0.01, 0.03, 0.0), (0.01, 0.01, -0.02, 0.04)
    alone = {"a": a, "b": b}
    fixed = {"a": (0.6,) * 4, "b": (0.4,) * 4}
    total = tuple(0.6 * x + 0.4 * y for x, y in zip(a, b, strict=True))
    out = contributions(alone, fixed, total)
    # Fixed weights give the share of #299: the weight times the mean return.
    assert out["contribution a return"].value == pytest.approx(0.6 * statistics.fmean(a))
    risk = 0.4 * statistics.covariance(b, total) / statistics.variance(total)
    assert out["contribution b risk"].value == pytest.approx(risk)
    # Weights that change sum each period's part, and the shares still add up to the whole.
    path = {"a": (1.0, 0.0, 0.5, 0.25), "b": (0.0, 1.0, 0.5, 0.75)}
    moved = tuple(path["a"][i] * a[i] + path["b"][i] * b[i] for i in range(4))
    out = contributions(alone, path, moved)
    parts = [w * r for w, r in zip(path["a"], a, strict=True)]
    assert out["contribution a return"].value == pytest.approx(statistics.fmean(parts))
    assert out["contribution a return"].value != pytest.approx(0.4375 * statistics.fmean(a))
    total_return = out["contribution a return"].value + out["contribution b return"].value
    assert total_return == pytest.approx(statistics.fmean(moved))
    risks = out["contribution a risk"].value + out["contribution b risk"].value
    assert risks == pytest.approx(1.0)
    with pytest.raises(ValueError, match="zip"):  # a weight for each period, no fewer
        contributions(alone, {"a": (1.0,) * 3, "b": (0.0,) * 4}, moved)


def test_the_weights_in_force_are_the_last_set_at_or_before_each_start():
    d = [AT + timedelta(days=i) for i in range(5)]
    seen = {d[3]: {"a": 1.0}, d[1]: {"a": 0.25, "b": 0.75}}  # in any order
    assert in_force(seen, d, ["a", "b"]) == {
        "a": (0.0, 0.25, 0.25, 1.0, 1.0), "b": (0.0, 0.75, 0.75, 0.0, 0.0)}  # fmt: skip
    assert in_force({}, d[:2], ["a"]) == {"a": (0.0, 0.0)}


def test_the_combined_policy_writes_the_weights_it_sets():
    reg, p, records = _world()
    seen = {}
    combined(reg, p, records, TARGETS, seen=seen)(AT, {})
    assert seen == {AT: {"a": pytest.approx(0.6), "b": pytest.approx(0.4)}}


def test_a_portfolio_keeps_each_holding_s_mean_weight():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert e.weights == {"a": pytest.approx(0.6), "b": pytest.approx(0.4)}
    a = statistics.fmean(e.members["a"])
    assert e.metrics["contribution a return"].value == pytest.approx(0.6 * a)


def test_a_windowed_weighting_s_contributions_use_its_changing_weights():
    reg, p, records = _world(weights=(None, None))
    ruled = replace(p, weighting="inverse_volatility", window=10)
    reg = replace(reg, portfolios={"p": ruled})
    e = evaluate_portfolio(reg, records, ruled, TARGETS, AT, Settings(FREE))
    assert sum(e.weights.values()) == pytest.approx(1.0)
    assert e.weights["a"] != pytest.approx(0.5)  # not 1/N
    portfolio_mean = statistics.fmean(r for _t, r, _b in e.series)
    returns = e.metrics["contribution a return"].value + e.metrics["contribution b return"].value
    assert returns == pytest.approx(portfolio_mean, rel=0.05)
    naive = sum(e.weights[s] * statistics.fmean(e.members[s]) for s in "ab")
    assert returns != pytest.approx(naive, rel=1e-6)  # each period's own weight, not the mean


def _portfolio_files(tmp_path):
    from tests.test_units import DATASET, STRATEGY, TICKER, _write

    reg = tmp_path / "registry"
    _write(reg, "datasets", "prices", DATASET)
    for t in ("AAA", "BBB"):
        _write(reg, "tickers", t, TICKER.format(symbol=t))
    _write(reg, "strategies", "hold-a", STRATEGY.format(tickers="AAA"))
    _write(reg, "strategies", "hold-b", STRATEGY.format(tickers="BBB"))
    held = "".join(f"  - strategy: {s}\n    weight: 0.5\n" for s in ("hold-a", "hold-b"))
    _write(
        reg, "portfolios", "mix", f"name: M\ndescription: D\nstatus: prelive\nstrategies:\n{held}"
    )
    store = Store(tmp_path / "store")
    for i, t in enumerate(("AAA", "BBB")):
        for line in _walk(40, seed=i):
            seen = datetime.fromisoformat(line["seen_at"])
            store.record(Source("prices", t), [Bar(line["time"], line["values"])], seen)
    return reg, store


# These tests run open_familyoffice.commands.evaluate_portfolio through the CLI.


def test_the_command_evaluates_a_portfolio_and_records_it(tmp_path, monkeypatch):
    reg, store = _portfolio_files(tmp_path)
    codes = {"hold-a": lambda _d, _n: {"AAA": 1.0}, "hold-b": lambda _d, _n: {"BBB": 1.0}}
    monkeypatch.setattr("open_familyoffice.strategies.implementation", codes.get)
    args = ["evaluate-portfolio", "mix", "--store", str(tmp_path / "store"), "--registry", str(reg)]
    out = CliRunner().invoke(cli.main, args)
    assert out.exit_code == 0, out.output
    assert out.stdout.startswith("mix: ") and "look-ahead oracle" in out.stdout
    stages = [f"[{i + 1}/4] mix: {s}" for i, s in enumerate(STAGES)]  # (#1748)
    stages[0] += " on 40 times"
    assert [line for line in out.stderr.splitlines() if line.startswith("[")] == stages
    assert len(store.evaluations("portfolios", "mix")) == 1


def test_the_command_refuses_an_unknown_portfolio_or_a_strategy_with_no_code(tmp_path, monkeypatch):
    reg, _ = _portfolio_files(tmp_path)
    args = ["--store", str(tmp_path / "store"), "--registry", str(reg)]
    out = CliRunner().invoke(cli.main, ["evaluate-portfolio", "nope", *args])
    assert out.exit_code != 0 and "no portfolio 'nope' in the registry" in out.output

    def code(sid):
        return None if sid == "hold-b" else (lambda _d, _n: {"AAA": 1.0})

    monkeypatch.setattr("open_familyoffice.strategies.implementation", code)
    out = CliRunner().invoke(cli.main, ["evaluate-portfolio", "mix", *args])
    assert out.exit_code != 0 and "no rule, and no code in strategies/, for hold-b" in out.output
    monkeypatch.setattr("open_familyoffice.strategies.implementation", lambda _sid: None)
    out = CliRunner().invoke(cli.main, ["evaluate-portfolio", "mix", *args])
    assert "no rule, and no code in strategies/, for hold-a, hold-b" in out.output


def test_the_weights_multiply_each_strategys_shares():
    reg, p, records = _world()
    halves = {"a": lambda _d, _n: {"AAA": 0.5}, "b": lambda _d, _n: {"BBB": 0.25}}
    assert combined(reg, p, records, halves)(AT, {}) == {
        "AAA": pytest.approx(0.3), "BBB": pytest.approx(0.1)}  # fmt: skip


def test_the_market_takes_the_backfill_delays_and_stepm_fits_a_short_run(monkeypatch):
    from open_familyoffice import portfolios

    reg, p, records = _world()
    seen = {}
    real_market, real_judge = portfolios.market, portfolios.judge

    def spy_market(lines, at, delays, quotes):
        seen["delays"] = delays
        return real_market(lines, at, delays, quotes)

    def spy_judge(case):
        seen["case"] = case
        return real_judge(case)

    monkeypatch.setattr(portfolios, "market", spy_market)
    monkeypatch.setattr(portfolios, "judge", spy_judge)
    monkeypatch.setitem(fetchers.BACKFILL, "prices", timedelta(hours=2))
    short = {src: lines[:4] for src, lines in records.items()}
    evaluate_portfolio(reg, short, p, TARGETS, AT, Settings(FREE))
    assert seen["delays"] == {"AAA": timedelta(hours=2), "BBB": timedelta(hours=2)}
    assert (seen["case"].lags, seen["case"].block) == (2, 3)  # three periods from four closes
    longer = {src: lines[:8] for src, lines in records.items()}
    evaluate_portfolio(reg, longer, p, TARGETS, AT, Settings(FREE))
    assert (seen["case"].lags, seen["case"].block) == (5, 5)  # seven periods: both capped at 5


def test_the_verdict_reads_the_run_s_exposure_and_each_holding_runs_at_its_horizon(monkeypatch):
    from open_familyoffice import portfolios
    from open_familyoffice.evaluation.verdict import mean_gross

    reg, p, records = _world()
    reg.strategies["a"] = replace(reg.strategies["a"], horizon="weekly")
    seen, runs, horizons = {}, [], []
    real_simulate, real_judge = portfolios.simulate, portfolios.judge

    def spy_simulate(m, policy, model, capital, horizon=None, **caps):
        horizons.append(horizon)
        runs.append(real_simulate(m, policy, model, capital, horizon, **caps))
        return runs[-1]

    def spy_judge(case):
        seen["case"] = case
        return real_judge(case)

    monkeypatch.setattr(portfolios, "simulate", spy_simulate)
    monkeypatch.setattr(portfolios, "judge", spy_judge)
    evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert seen["case"].exposure == mean_gross(runs[0].held)
    assert horizons[-2:] == ["weekly", "daily"]  # each holding alone, at its own horizon


def test_each_strategy_reads_its_own_data_through_the_registry():
    reg, p, records = _world()
    reading = {"a": lambda d, _n: {"AAA": 1.0 if d.ticker("AAA") else 0.0},
               "b": lambda d, _n: {"BBB": 1.0 if d.ticker("BBB") else 0.0}}  # fmt: skip
    e = evaluate_portfolio(reg, records, p, reading, AT, Settings(FREE))
    assert e.metrics["contribution a return"].value != 0.0
    last = datetime.fromisoformat(records[Source("prices", "AAA")][-1]["time"])
    assert combined(reg, p, records, reading)(last, {}) == {  # read while both trade (#1393)
        "AAA": pytest.approx(0.6), "BBB": pytest.approx(0.4)}  # fmt: skip


def test_a_stress_series_is_read_as_known_at_the_evaluation():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT,
                           Settings(FREE, factor=Source("prices", "BBB")))  # fmt: skip
    assert "stress factor share" in e.metrics


def test_a_portfolios_us_dividends_are_net_of_withholding():
    reg, p, records = _world()
    records[Source("prices", "AAA")][60]["values"]["Dividends"] = 2.0
    net = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE, regime="ae"))
    gross = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE, regime="us"))
    assert sum(r for _t, r, _b in net.series) < sum(r for _t, r, _b in gross.series)


def test_stepm_gets_the_settings_seed(monkeypatch):
    seen = []

    def fake(*args, seed, **kwargs):
        seen.append(seed)
        return []

    monkeypatch.setattr(verdict, "stepm", fake)
    reg, p, records = _world()
    evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE, seed=7))
    assert seen == [7]


def test_the_series_benchmark_is_buy_and_hold():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    m = market({t: records[Source("prices", t)] for t in ("AAA", "BBB")}, AT)
    held = benchmark_runs(m, ["AAA", "BBB"], FREE, Settings(FREE).capital)[0]
    assert [b for _t, _r, b in e.series] == pytest.approx(list(held.returns))


def test_the_benchmark_resizes_a_pair_at_the_portfolio_s_finest_horizon(monkeypatch):
    from open_familyoffice import portfolios

    reg, p, records = _world()
    reg.strategies["a"] = replace(reg.strategies["a"], horizon="monthly")
    reg.strategies["b"] = replace(reg.strategies["b"], horizon="weekly")
    seen = []

    def spy(m, tickers, model, capital, horizon):
        seen.append(horizon)
        raise RuntimeError("stop")

    monkeypatch.setattr(portfolios, "benchmark_runs", spy)
    with pytest.raises(RuntimeError, match="stop"):
        evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert seen == ["weekly"]  # buy and hold resizes a currency pair when the portfolio acts


def test_the_portfolios_run_reads_through_the_settings_feed():
    reg, p, records = _world()

    def leaky(lines, _t, _delay):  # every bar, the future too
        return [Bar(b.time.isoformat(), b.values) for b in known_at(lines, AT)]

    def peek(data, _now):  # long only when it sees the whole series
        return {"AAA": 1.0 if len(data.ticker("AAA")) == 120 else 0.0}

    targets = {"a": peek, "b": lambda _d, _n: {}}
    e = evaluate_portfolio(reg, records, p, targets, AT, Settings(FREE, feed=leaky))
    assert any(r != 0 for _t, r, _b in e.series)
    # Each holding's run alone reads through it too, so "a" holds AAA there (#595).
    assert "capital overlap a" in e.metrics


def test_a_portfolio_s_beta_is_against_buy_and_hold():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    returns, base = [r for _t, r, _b in e.series], [b for _t, _r, b in e.series]
    assert e.metrics["beta, benchmark"] == betas.beta(returns, base, 5)  # no bills here


def test_a_portfolio_acts_when_its_most_frequent_strategy_is_due():
    swing = {s: (lambda d, _n, t=t: {t: 1.0 if len(d.ticker(t)) % 2 else 0.5})
             for s, t in (("a", "AAA"), ("b", "BBB"))}  # fmt: skip
    reg, p, records = _world()
    daily = evaluate_portfolio(reg, records, p, swing, AT, Settings(FREE))
    for s in ("a", "b"):
        reg.strategies[s] = replace(reg.strategies[s], horizon="monthly")
    monthly = evaluate_portfolio(reg, records, p, swing, AT, Settings(FREE))
    assert monthly.metrics["turnover"].value < daily.metrics["turnover"].value / 5
    reg.strategies["b"] = replace(reg.strategies["b"], horizon="daily")
    mixed = evaluate_portfolio(reg, records, p, swing, AT, Settings(FREE))
    # Only the daily member's half swings each day: the monthly one keeps its targets (#3552).
    turnovers = [e.metrics["turnover"].value for e in (monthly, mixed, daily)]
    assert turnovers[0] * 5 < turnovers[1] < turnovers[2] / 2


def test_shared_pool_evaluate_portfolio_passes_cap_to_pool_report():
    from open_familyoffice.units import SHARED_POOL

    reg, p, records = _world()
    capped = replace(p, weighting=SHARED_POOL, cap=0.5)
    targets = {"a": lambda _d, _n: {"AAA": 0.8}, "b": lambda _d, _n: {"BBB": 0.4}}
    e = evaluate_portfolio(reg, records, capped, targets, AT, Settings(FREE))
    # Cap of 0.5 limits 'a' to 0.5, so 0.5 + 0.4 = 0.9 <= 1.0 (never scales down).
    assert e.metrics["pool scaled down"].value == 0.0


def test_the_command_refuses_a_portfolio_that_reads_one_series_at_two_bars(tmp_path, monkeypatch):
    reg, _ = _portfolio_files(tmp_path)
    codes = {"hold-a": lambda _d, _n: {"AAA": 1.0}, "hold-b": lambda _d, _n: {"BBB": 1.0}}
    monkeypatch.setattr("open_familyoffice.strategies.implementation", codes.get)

    def mixed(registry, store, held):
        raise ValueError("prices/AAA is read as hourly and as daily bars")

    monkeypatch.setattr("open_familyoffice.strategies.records", mixed)
    args = ["evaluate-portfolio", "mix", "--store", str(tmp_path / "store"), "--registry", str(reg)]
    out = CliRunner().invoke(cli.main, args)
    assert out.exit_code != 0 and "prices/AAA is read as hourly and as daily bars" in out.output


def test_a_portfolio_pays_its_tickers_quoted_spreads():
    reg, p, records = _world()
    plain = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    wide = Spread(500.0, date(2000, 1, 1), "https://example.org", date(2026, 11, 29))
    tickers = {t: replace(k, spread=wide) for t, k in reg.tickers.items()}
    quoted = evaluate_portfolio(replace(reg, tickers=tickers), records, p, TARGETS, AT,
                                Settings(FREE))  # fmt: skip
    assert quoted.metrics["costs"].value > plain.metrics["costs"].value


def test_each_member_s_returns_alone_line_up_with_the_portfolio_s_times():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert list(e.members) == ["a", "b"]  # in the portfolio's order (#1351)
    assert all(len(rs) == len(e.series) for rs in e.members.values())
    m = market({"AAA": records[Source("prices", "AAA")]}, AT)
    alone = simulate(m, lambda _n, _d: {"AAA": 1.0}, FREE, Settings(FREE).capital)
    assert [t for t, _r, _b in e.series] == list(alone.times)
    assert list(e.members["a"]) == pytest.approx(list(alone.returns))
    weighted = statistics.fmean(e.members["a"]) * 0.6
    assert e.metrics["contribution a return"].value == pytest.approx(weighted)


def test_a_futures_holding_pays_its_fees_by_the_contract_and_its_rolls():
    from open_familyoffice.costs import futures
    from open_familyoffice.costs.contracts import Contract
    from open_familyoffice.costs.costs import VENUES

    reg, p, records = _world()
    front = Contract(50, ("H", "M", "U", "Z"), "Yahoo's front month", "provider", "none")
    reg.tickers["AAA"] = replace(reg.tickers["AAA"], market="futures", contract=front)
    venue = VENUES["ibkr-us-futures"]
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(venue))
    m = market({t: records[Source("prices", t)] for t in ("AAA", "BBB")}, AT)
    priced = futures.priced(m, {"AAA": front, "BBB": None})
    assert priced.multipliers == {"AAA": 50.0} and priced.rolls["AAA"]
    capital = Settings(venue).capital
    run = simulate(priced, combined(reg, p, records, TARGETS), venue, capital, "daily")
    assert [r for _t, r, _b in e.series] == pytest.approx(list(run.returns))
    # Charged a fee for each unit, as a stock, the same holding costs more.
    unpriced = simulate(m, combined(reg, p, records, TARGETS), venue, capital, "daily")
    assert sum(unpriced.returns) < sum(run.returns)


def test_a_paced_policy_counts_the_periods_the_runs_have_passed():
    times = [AT + timedelta(days=i) for i in range(6)]  # 5 periods
    pace = Paced("runs", times, 4)
    assert pace.progress.total == 20
    pace.progress.done = 3  # run 0 acted last at its period 3
    policy = pace(1, lambda _now, drifted: {"AAA": 0.5, **drifted})
    assert policy(times[0], {"BBB": 0.1}) == {"AAA": 0.5, "BBB": 0.1}
    assert pace.progress.done == 5  # all of run 0's periods, and none of run 1's
    assert policy(times[3], {}) == {"AAA": 0.5}
    assert pace.progress.done == 8  # run 0's 5, and the 3 periods before times[3]
    pace.finish()
    assert pace.progress.done == 20


def test_a_portfolio_s_simulate_phase_says_how_far_its_runs_are(monkeypatch, capsys):
    made = []

    class Counted(Progress):  # a line at each act, and every counter kept for the test
        def __init__(self, what, total):
            super().__init__(what, total, interval=0.0, tty=False)
            made.append(self)

    monkeypatch.setattr(paced, "Progress", Counted)
    reg, p, records = _world()
    evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    (progress,) = made
    periods = progress.total // 4  # the portfolio, the oracle and its 2 strategies alone
    assert progress.total == 4 * periods and progress.done == progress.total
    err = capsys.readouterr().err.splitlines()
    lines = [x for x in err if x.startswith("p: periods simulated")]
    assert lines[0] == f"p: periods simulated: 0/{progress.total}, 0 s so far"
    assert any(f"{2 * periods + 1}/" in x for x in lines)  # into the third run, its first alone
    assert any(f"{3 * periods + 1}/" in x for x in lines)  # into the last, its second alone
    counts = [int(x.split(": ")[2].split("/")[0]) for x in lines]
    assert counts == sorted(counts)  # each run counts on from the runs before it
    assert lines[-1].startswith(f"p: periods simulated: {progress.total}/{progress.total}")


def test_a_portfolio_s_market_rolls_a_future_on_its_own_bars(tmp_path):
    # A future with a stated last trading day rolls at its own bars, as in a strategy's run.
    from open_familyoffice import strategies, units

    reg = units.load()
    unit = reg.strategies["hog-corn-ratio-low"]
    days = [AT.replace(year=2024, month=1, day=29) + timedelta(days=i) for i in range(21)]
    bars = [Bar(t.isoformat(), {"Open": 100.0, "Close": 100.0}) for t in days if t.weekday() < 5]
    store = Store(tmp_path)
    for t in unit.tickers:
        store.record(reg.tickers[t].sources[0], bars, AT.replace(year=2024, month=3, day=1))
    records = strategies.records(reg, store, [unit])
    p = Portfolio("hogs", "H", "D", "prelive", (Holding(unit.id, 1.0),), list(unit.tickers))
    m, _, _ = portfolio_market(reg, records, p, AT.replace(year=2024, month=3, day=1),
                               Settings(FREE))  # fmt: skip
    assert m.roll_bars["HE"] and "HE" not in m.rolls  # the rule's own roll, not an estimate


def _hourly_walk(hours, seed, vol=0.002):
    r, p, lines = random.Random(seed), 100.0, []
    for h in range(hours):
        p *= math.exp(r.gauss(0, vol))
        t = datetime(2020, 1, 1, tzinfo=UTC) + timedelta(hours=h)
        lines.append({"time": t.isoformat(), "seen_at": (t + timedelta(minutes=5)).isoformat(),
                      "values": {"Close": p, "High": p * 1.001, "Low": p * 0.999}})  # fmt: skip
    return lines


def _mixed_bars_world(days=100):
    """An hourly member and a monthly member that both trade AAA (#2614)."""
    from open_familyoffice.strategies import DailyBars

    reg, _p, _records = _world()
    hourly = Strategy("h", "H", "D", "hourly", "prelive", ("AAA",), ())
    monthly = Strategy("m", "M", "D", "monthly", "prelive", ("AAA",), ())
    p = Portfolio("hm", "HM", "D", "prelive", (Holding("h", 0.5), Holding("m", 0.5)), ["AAA"])
    reg = replace(reg, strategies={"h": hourly, "m": monthly}, portfolios={"hm": p})
    aaa = Source("prices", "AAA")
    records = {aaa: _hourly_walk(24 * days, seed=1),
               DailyBars("prices", "AAA"): _walk(days, seed=2)}  # fmt: skip
    return reg, p, records


def _gaps(seen):
    """The shortest step between the bars that a member saw, in hours."""
    times = [datetime.fromisoformat(b.time) for b in seen]
    return min((b - a for a, b in zip(times, times[1:], strict=False)), default=None)


def test_a_portfolio_holds_an_hourly_and_a_monthly_member_of_one_ticker(monkeypatch):
    from open_familyoffice.evaluation.stats import fragility
    from open_familyoffice.strategies import DailyBars

    reg, p, records = _mixed_bars_world()
    seen, scaled = {}, set()
    probe = fragility.probe

    def watching(run, m, recs, price_sources, *args):
        scaled.update(price_sources)
        return probe(run, m, recs, price_sources, *args)

    monkeypatch.setattr(fragility, "probe", watching)

    def looking(sid):
        def targets(d, _n):
            seen[sid] = d.ticker("AAA")
            return {"AAA": 1.0 if len(seen[sid]) % 2 else 0.5}

        return targets

    e = evaluate_portfolio(reg, records, p, {s: looking(s) for s in ("h", "m")}, AT,
                           Settings(FREE))  # fmt: skip
    assert len(e.series) > 24 * 50  # the portfolio is priced on the hourly bars
    assert _gaps(seen["h"]) == timedelta(hours=1)  # the hourly member reads hourly bars
    assert _gaps(seen["m"]) == timedelta(days=1)  # and the monthly member its daily bars
    # The Covid window scales both of AAA's series, so each member sees the crisis scaled.
    assert scaled == {Source("prices", "AAA"), DailyBars("prices", "AAA")}
    assert any(k.startswith("the Covid crash") for k in e.metrics)


def test_a_daily_portfolio_keeps_its_daily_bars_in_records_that_hold_hourly_ones():
    from open_familyoffice.portfolios import portfolio_market
    from open_familyoffice.strategies import DailyBars

    reg, _p, records = _mixed_bars_world()
    daily = Portfolio("d", "D", "D", "prelive", (Holding("m", 1.0),), ["AAA"])
    m, view, _ = portfolio_market(reg, records, daily, AT, Settings(FREE))
    assert m.times[1] - m.times[0] == timedelta(days=1)
    assert view[Source("prices", "AAA")] == records[DailyBars("prices", "AAA")]
    assert not any(isinstance(k, DailyBars) for k in view)


def test_a_portfolio_drops_a_bad_print_from_a_slower_members_daily_bars():
    from open_familyoffice.portfolios import portfolio_market
    from open_familyoffice.strategies import DailyBars

    reg, p, records = _mixed_bars_world()
    key = DailyBars("prices", "AAA")
    bad = [dict(line) for line in records[key]]
    bad[50] = {**bad[50], "values": {"Close": bad[50]["values"]["Close"] * 100}}
    _m, view, dropped = portfolio_market(reg, {**records, key: bad}, p, AT, Settings(FREE))
    assert len(view[key]) == len(bad) - 1  # the spike is gone from the monthly member's bars
    assert dropped == {}  # the hourly series the market prices has no bad print


def test_a_portfolio_forwards_chosen_by_results_to_its_verdict():
    from datetime import date

    reg, p, records = _world()
    chosen = replace(p, chosen_by_results=date(2026, 12, 25))
    ev = evaluate_portfolio(reg, records, chosen, TARGETS, AT, Settings(FREE))
    sel = [c for c in ev.checks if c.name == "member selection"]
    assert len(sel) == 1 and not sel[0].passed and "2026-12-25" in sel[0].reason
