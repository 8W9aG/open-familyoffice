"""The stress and liquidity report on a backtest (#219)."""

import math
import random
import re
import statistics
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.evaluation import conditions
from open_familyoffice.evaluation.benchmarks import buy_and_hold
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.harness import Market, Settings, evaluate, simulate
from open_familyoffice.evaluation.stats.stress import (
    CRISES,
    MODELS,
    PARTICIPATION,
    by_condition,
    crises,
    factor_changes,
    factor_rows,
    factor_share,
    leverage,
    liquidity,
    market_conditions,
)
from open_familyoffice.units import Source
from tests.test_harness import FREE, _registry, _walk

T0 = datetime(2008, 9, 1, tzinfo=UTC)


def _market(closes, volumes=None, start=T0):
    times = [start + timedelta(days=i) for i in range(len(next(iter(closes.values()))))]
    vols = {t: dict(zip(times, v, strict=True)) for t, v in (volumes or {}).items()}
    return Market(times, {t: dict(zip(times, c, strict=True)) for t, c in closes.items()},
                  {t: {} for t in closes}, {t: {} for t in closes}, vols)  # fmt: skip


def test_leverage_reads_the_held_weights():
    m = _market({"A": [100.0, 110.0, 99.0], "B": [50.0, 50.0, 60.0]})
    run = simulate(m, lambda now, _w: {"A": 1.5, "B": -0.5} if now == m.times[0]
                   else {"A": 0.5}, FREE, 1000.0)  # fmt: skip
    out = leverage(run)
    assert out["max gross exposure"] == Estimate(2.0)
    assert out["mean gross exposure"] == Estimate(1.25)
    assert out["max net exposure"] == Estimate(1.0)
    assert out["time in market"] == Estimate(1.0)
    # Two daily periods spanning 1 day: annualised excess (no bills) / mean gross exposure.
    expected_ce = statistics.fmean(run.returns) / 1.25 * 2 * 365.25
    assert out["capital efficiency"] == Estimate(pytest.approx(expected_ce))


def test_leverage_separates_time_in_market_and_strips_bill_rate_from_capital_efficiency():
    m = _market({"A": [100.0, 100.0, 102.0, 102.0]})
    bills = {m.times[1]: 0.001, m.times[2]: 0.001, m.times[3]: 0.001}
    m = replace(m, cash=bills)
    # Invested at 50% on 1 of 3 periods only: time in market is 1/3, mean gross is 1/6.
    run = simulate(m, lambda now, _w: {"A": 0.5} if now == m.times[1] else {}, FREE, 1000.0)
    out = leverage(run)
    assert out["time in market"] == Estimate(pytest.approx(1 / 3))
    assert out["mean gross exposure"] == Estimate(pytest.approx(1 / 6))
    # Excess over bills on the 3 periods, divided by mean gross (1/6) and annualised.
    excess = [r - b for r, b in zip(run.returns, run.bills, strict=True)]
    expected_ce = (statistics.fmean(excess) / (1 / 6)) * (3 * 365.25 / 2)
    assert out["capital efficiency"] == Estimate(pytest.approx(expected_ce))
    # Zero exposure or a single-period zero span omits capital efficiency.
    flat = simulate(m, lambda _n, _w: {}, FREE, 1000.0)
    out_flat = leverage(flat)
    assert out_flat["time in market"] == Estimate(0.0)
    assert "capital efficiency" not in out_flat
    one = _market({"A": [100.0, 105.0]})
    out_one = leverage(simulate(one, lambda _n, _w: {"A": 1.0}, FREE, 1000.0))
    assert out_one["time in market"] == Estimate(1.0)
    assert "capital efficiency" not in out_one


def _uncapped(m):
    """The market with no volumes, so the harness caps no fill (#383).

    A test can then build a position larger than the market could take, to measure it.
    """
    return replace(m, volumes={})


def test_liquidity_compares_each_position_with_the_volume_known_then():
    m = _market({"A": [100.0, 200.0, 200.0]}, {"A": [40.0, 10.0, 10.0]})
    run = simulate(_uncapped(m), lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    # Day 1: 10 shares against 40. Day 2: wealth 2,000 buys 10 shares, against (40 + 10)/2.
    out = liquidity(run, m, 1000.0)
    assert out["max share of daily volume"] == Estimate(pytest.approx(0.4))
    assert out["days to exit"] == Estimate(pytest.approx(0.4 / PARTICIPATION))


def test_liquidity_skips_tickers_with_no_volume_and_counts_zero_volume_as_infinite():
    m = _market({"A": [100.0, 100.0, 100.0]})
    out = liquidity(simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), m, 1000.0)
    assert out == {"max fill share of bar volume": Estimate(0.0),
                   "fills capped by volume": Estimate(0.0),
                   "fills with no volume": Estimate(1.0),
                   "fills with no impact": Estimate(1.0)}  # fmt: skip
    dry = _market({"A": [100.0, 100.0, 100.0]}, {"A": [0.0, 0.0, 0.0]})
    out = liquidity(simulate(dry, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), dry, 1000.0)
    assert math.isinf(out["days to exit"].value)
    cash = liquidity(simulate(dry, lambda _n, _w: {"A": 0.0}, FREE, 1000.0), dry, 1000.0)
    assert "days to exit" not in cash and cash["fills with no volume"] == Estimate(0.0)


def test_liquidity_averages_only_the_last_twenty_days():
    volumes = [1000.0] * 5 + [10.0] * 25
    m = _market({"A": [100.0] * 30}, {"A": volumes})
    out = liquidity(simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), m, 1000.0)
    assert out["max share of daily volume"].value == pytest.approx(1.0)  # 10 shares, 10 a day


def test_a_crisis_window_reports_its_return_drawdown_and_co_movement():
    a = [100.0, 90.0, 80.0, 85.0, 70.0]
    b = [50.0, 46.0, 41.0, 44.0, 35.0]
    m = _market({"A": a, "B": b})
    run = simulate(m, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    out = crises(run, m)
    name = CRISES[1][0]
    assert out[f"{name}: return"].value == pytest.approx(math.prod(1 + r for r in run.returns) - 1)
    assert 0 < out[f"{name}: drawdown"].value < 1
    assert out[f"{name}: co-movement"].value > 0.9  # the two fell together
    assert not any(k.startswith(CRISES[0][0]) for k in out)  # 1998 isn't reached


@pytest.mark.parametrize("day", [CRISES[1][1], CRISES[1][2]])
def test_a_period_that_ends_on_a_window_s_first_or_last_day_is_in_it(day):
    end = datetime.fromisoformat(day).replace(tzinfo=UTC)
    m = _market({"A": [100.0, 90.0]}, start=end - timedelta(days=1))
    out = crises(simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), m)
    assert out[f"{CRISES[1][0]}: return"].value == pytest.approx(-0.1)


def test_co_movement_needs_two_tickers_and_three_periods():
    m = _market({"A": [100.0, 90.0, 80.0, 85.0]})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert f"{CRISES[1][0]}: co-movement" not in crises(run, m)
    two = _market({"A": [100.0, 90.0, 95.0], "B": [10.0, 9.0, 9.5]})
    short = simulate(two, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    assert f"{CRISES[1][0]}: co-movement" not in crises(short, two)
    flat = _market({"A": [100.0, 90.0, 80.0, 85.0], "B": [10.0, 10.0, 10.0, 10.0]})
    held = simulate(flat, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    assert f"{CRISES[1][0]}: co-movement" not in crises(held, flat)  # B never moved


def test_no_window_is_reached_outside_the_crises():
    m = _market({"A": [100.0, 101.0, 102.0]}, start=datetime(2015, 6, 1, tzinfo=UTC))
    assert crises(simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), m) == {}


def test_the_factor_share_is_the_squared_correlation():
    returns = [0.01, -0.02, 0.03, 0.0]
    changes = [0.1, -0.3, 0.2, 0.05]
    assert factor_share(returns, changes) == pytest.approx(
        statistics.correlation(returns, changes) ** 2)  # fmt: skip
    assert factor_share(returns, [0.0] * 4) == 0.0
    two = [0.1, 0.1, -0.1, -0.1]  # only two values, which still have a spread
    assert factor_share([0.02, 0.01, -0.01, -0.03], two) > 0.5
    assert factor_share([0.0] * 4, changes) == 0.0


@pytest.mark.parametrize(("returns", "changes", "message"), [
    ([0.1, 0.2, 0.3], [0.1, 0.2], "the stress series' periods differ from the strategy's"),
    ([0.1, 0.2], [0.1, 0.2], "2 period(s): a factor share needs at least 3"),
])  # fmt: skip
def test_the_factor_share_refuses_what_it_cant_compare(returns, changes, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        factor_share(returns, changes)


def test_factor_changes_use_the_last_level_known_at_each_end():
    times = [T0 + timedelta(days=i) for i in range(3)]
    levels = {T0 - timedelta(days=3): 2.0, T0 + timedelta(hours=12): 2.5, times[2]: 3.0}
    assert factor_changes(levels, times) == [0.5, 0.5]
    with pytest.raises(ValueError, match="^the stress series has no level by"):
        factor_changes({times[1]: 1.0}, times)


def test_the_evaluation_carries_the_stress_report():
    reg, s = _registry(["AAA"])
    rates = Source("fred", "BAA10Y")
    lines = _walk(60, seed=3)
    for line in lines:
        line["values"]["Volume"] = 1e6
    spread = [{"time": line["time"], "seen_at": line["seen_at"],
               "values": {"value": 2.0 + 0.01 * i}} for i, line in enumerate(lines)]  # fmt: skip
    records = {Source("prices", "AAA"): lines, rates: spread}
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0},
                 datetime(2022, 6, 1, tzinfo=UTC), Settings(FREE, factor=rates))  # fmt: skip
    assert e.metrics["max gross exposure"] == Estimate(1.0)
    assert e.metrics["max share of daily volume"].value > 0
    assert 0 <= e.metrics["stress factor share"].value <= 1
    plain = evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0},
                     datetime(2022, 6, 1, tzinfo=UTC), Settings(FREE))  # fmt: skip
    assert "stress factor share" not in plain.metrics


def test_a_back_filled_stress_series_is_read_through_its_delay():
    reg, s = _registry(["AAA"])
    vix = Source("yahoo-finance", "^VIX")
    lines = _walk(40, seed=3)
    late = (datetime(2026, 1, 5, tzinfo=UTC)).isoformat()
    levels = [{"time": line["time"], "seen_at": late, "values": {"Close": 20.0 + (i % 3)}}
              for i, line in enumerate(lines)]  # fmt: skip
    e = evaluate(reg, {Source("prices", "AAA"): lines, vix: levels}, s,
                 lambda _d, _n: {"AAA": 1.0}, datetime(2022, 6, 1, tzinfo=UTC),
                 Settings(FREE, factor=vix))  # fmt: skip
    assert 0 <= e.metrics["stress factor share"].value <= 1


def test_co_movement_needs_only_three_periods_and_a_pair_that_both_move():
    three = _market({"A": [100.0, 90.0, 80.0, 85.0], "B": [10.0, 9.0, 8.0, 8.5]})
    run = simulate(three, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    assert crises(run, three)[f"{CRISES[1][0]}: co-movement"].value == pytest.approx(1.0)
    # The flat ticker sorts first here, so the pair's first side is the one that never moves.
    flat = _market({"A": [10.0, 10.0, 10.0, 10.0], "B": [100.0, 90.0, 80.0, 85.0]})
    held = simulate(flat, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    assert f"{CRISES[1][0]}: co-movement" not in crises(held, flat)


def test_co_movement_skips_a_ticker_whose_prices_ended_after_it_was_sold():
    a = [100.0, 90.0, 80.0, 85.0, 70.0]
    b = [50.0, 46.0, 41.0, 44.0, 35.0]
    c = [20.0, 18.0, 16.0, 17.0, 14.0]
    m = _market({"A": a, "B": b, "C": c})
    # C is delisted after the second bar: it has no closes later (#1352).
    m.closes["C"] = {t: v for t, v in m.closes["C"].items() if t <= m.times[1]}
    run = simulate(m, lambda now, _w: {"A": 0.4, "B": 0.4, "C": 0.2} if now == m.times[0]
                   else {"A": 0.5, "B": 0.5}, FREE, 1000.0)  # fmt: skip
    flows = {t: [run.held[i].get(t, 0.0) * (p[i + 1] / p[i] - 1) for i in range(4)]
             for t, p in (("A", a), ("B", b), ("C", c))}  # fmt: skip
    assert flows["C"][1:] == [0.0, 0.0, 0.0]  # sold before its prices end
    pairs = [("A", "B"), ("A", "C"), ("B", "C")]
    assert crises(run, m)[f"{CRISES[1][0]}: co-movement"].value == pytest.approx(
        statistics.fmean(statistics.correlation(flows[x], flows[y]) for x, y in pairs)
    )


def test_a_ticker_that_isnt_held_in_a_period_adds_nothing_to_its_co_movement():
    a = [100.0, 90.0, 80.0, 85.0, 70.0]
    b = [50.0, 46.0, 41.0, 44.0, 35.0]
    m = _market({"A": a, "B": b})
    # B is held in the first and third periods only.
    run = simulate(m, lambda now, _w: {"A": 0.5, "B": 0.5} if now in (m.times[0], m.times[2])
                   else {"A": 0.5}, FREE, 1000.0)  # fmt: skip
    flows_a = [run.held[i]["A"] * (a[i + 1] / a[i] - 1) for i in range(4)]
    flows_b = [run.held[i].get("B", 0.0) * (b[i + 1] / b[i] - 1) for i in range(4)]
    assert flows_b[1] == flows_b[3] == 0.0
    assert crises(run, m)[f"{CRISES[1][0]}: co-movement"].value == pytest.approx(
        statistics.correlation(flows_a, flows_b)
    )


def test_a_ticker_with_no_volume_doesnt_hide_the_next_one():
    m = _market({"A": [100.0, 100.0, 100.0], "B": [10.0, 10.0, 10.0]}, {"B": [50.0, 50.0, 50.0]})
    run = simulate(_uncapped(m), lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    assert liquidity(run, m, 1000.0)["max share of daily volume"].value == pytest.approx(1.0)


def test_co_movement_counts_positions_with_only_two_distinct_contributions():
    m = _market({"A": [100.0, 110.0, 99.0, 108.9, 98.01], "B": [10.0, 11.0, 9.9, 10.89, 9.801]})
    run = simulate(m, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    assert crises(run, m)[f"{CRISES[1][0]}: co-movement"].value == pytest.approx(1.0)


def test_a_period_ending_on_a_window_s_last_day_counts():
    m = _market({"A": [100.0, 110.0, 121.0, 133.1]}, start=datetime(2009, 3, 29, 21, tzinfo=UTC))
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    out = crises(run, m)
    assert out[f"{CRISES[1][0]}: return"].value == pytest.approx(1.21 - 1)  # 30 and 31 March


def test_three_periods_are_enough_for_a_factor_share():
    assert factor_share([0.01, -0.02, 0.03], [0.1, -0.2, 0.3]) == pytest.approx(1.0)


# Market conditions (#328)


def test_factor_rows_read_each_series_last_level_and_skip_periods_before_one():
    times = [T0 + timedelta(days=i) for i in range(4)]
    a = {times[0]: 1.0, times[2]: 3.0}
    b = {times[2] - timedelta(hours=1): 10.0}
    assert factor_rows([a, b], times) == [None, [3.0, 10.0], [3.0, 10.0]]


def test_by_condition_reports_each_condition_with_a_period():
    returns = [0.01, -0.02, 0.03, -0.01, 0.02]
    labels = [None, 0, 0, 1, 0]
    out = by_condition(returns, labels, "mixture", 3)
    assert out["mixture condition 1 of 3: share"] == Estimate(0.75)
    mean = out["mixture condition 1 of 3: mean return"]
    assert mean.value == pytest.approx(statistics.fmean([-0.02, 0.03, 0.02]))
    assert mean.se == pytest.approx(statistics.stdev([-0.02, 0.03, 0.02]) / math.sqrt(3))
    assert out["mixture condition 1 of 3: drawdown"].value == pytest.approx(0.02)
    assert "mixture condition 1 of 3: Sortino" in out
    # One period: a mean with no error, and no Sortino ratio.
    assert out["mixture condition 2 of 3: mean return"] == Estimate(-0.01)
    assert out["mixture condition 2 of 3: share"] == Estimate(0.25)
    assert "mixture condition 2 of 3: Sortino" not in out
    assert not any(key.startswith("mixture condition 3 of 3") for key in out)


def test_by_condition_skips_an_empty_condition_and_goes_on_to_the_next():
    out = by_condition([0.01, -0.02, 0.03], [0, 2, 2], "Markov", 3)
    assert not any(key.startswith("Markov condition 2 of 3") for key in out)
    assert out["Markov condition 3 of 3: share"].value == pytest.approx(2 / 3)


def test_by_condition_refuses_labels_that_dont_match_the_returns():
    with pytest.raises(ValueError):
        by_condition([0.01, 0.02], [0], "mixture", 2)


def test_by_condition_leaves_out_a_sortino_ratio_with_no_loss():
    out = by_condition([0.01, 0.02], [0, 0], "Markov", 2)
    assert "Markov condition 1 of 2: Sortino" not in out
    assert out["Markov condition 1 of 2: mean return"].se == pytest.approx(0.005)  # two periods
    assert out["Markov condition 1 of 2: drawdown"] == Estimate(0.0)


def _factor_lines(lines, seed):
    r = random.Random(seed)
    out = []
    for i, line in enumerate(lines):
        calm = (i // 60) % 2 == 0
        out.append({"time": line["time"], "seen_at": line["seen_at"],
                    "values": {"value": r.gauss(0.0, 0.01 if calm else 0.04)}})  # fmt: skip
    return out


def test_the_evaluation_carries_the_run_in_each_market_condition():
    reg, s = _registry(["AAA"])
    lines = _walk(conditions.FIRST + 80, seed=3)
    market, credit = Source("french-library", "ff3.Mkt-RF"), Source("fred", "BAA10Y")
    records = {Source("prices", "AAA"): lines, market: _factor_lines(lines, 1),
               credit: _factor_lines(lines, 2)}  # fmt: skip
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0}, datetime(2030, 1, 1, tzinfo=UTC),
                 Settings(FREE, conditions=(market, credit)))  # fmt: skip
    for name, _memory in MODELS:
        shares = [v.value for k, v in e.metrics.items()
                  if k.startswith(f"{name} condition") and k.endswith(": share")]  # fmt: skip
        assert shares
        assert sum(shares) == pytest.approx(1.0)
    plain = evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0},
                     datetime(2030, 1, 1, tzinfo=UTC), Settings(FREE))  # fmt: skip
    assert not any(" condition " in key for key in plain.metrics)


def test_market_conditions_need_more_periods_than_a_first_fit():
    reg, s = _registry(["AAA"])
    lines = _walk(conditions.FIRST + 1, seed=3)
    factor = Source("fred", "BAA10Y")
    records = {Source("prices", "AAA"): lines, factor: _factor_lines(lines, 1)}
    e = evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0}, datetime(2030, 1, 1, tzinfo=UTC),
                 Settings(FREE, conditions=(factor,)))  # fmt: skip
    assert not any(" condition " in key for key in e.metrics)


def test_market_conditions_skip_the_periods_before_a_factor_starts():
    r = random.Random(5)
    closes = [100.0]
    for _ in range(conditions.FIRST + 40):
        closes.append(closes[-1] * (1 + r.gauss(0, 0.01)))
    m = _market({"A": closes})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    late = m.times[50:]  # the periods ending before it have no factor, too few remain
    factor = Source("fred", "BAA10Y")
    lines = [{"time": t.isoformat(), "seen_at": t.isoformat(),
              "values": {"value": 2.0 + (i % 7) * 0.1}} for i, t in enumerate(late)]  # fmt: skip
    at = datetime(2030, 1, 1, tzinfo=UTC)
    assert market_conditions(run, m, {factor: lines}, at, [factor]) == {}
    earlier = [{"time": t.isoformat(), "seen_at": t.isoformat(),
                "values": {"value": 2.0 + (i % 7) * 0.1}}
               for i, t in enumerate(m.times)]  # fmt: skip
    out = market_conditions(run, m, {factor: earlier}, at, [factor])
    shares = [v.value for k, v in out.items() if k.startswith("mixture") and k.endswith("share")]
    assert sum(shares) == pytest.approx(1.0)


# The harness's cap on each fill (#383)


def test_a_fill_under_the_cap_is_whole_and_its_share_is_recorded():
    m = _market({"A": [100.0, 100.0, 100.0]}, {"A": [1000.0, 1000.0, 1000.0]})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)  # 10 shares of 1,000
    assert run.held[0] == {"A": 1.0} and run.capped == 0 and run.unvolumed == 0
    assert run.max_fill_share == pytest.approx(0.01)


def test_a_fill_over_the_cap_is_cut_and_the_rest_waits_for_the_next_rebalance():
    m = _market({"A": [100.0] * 4}, {"A": [50.0, 50.0, 50.0, 50.0]})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    # 10 shares wanted, 5 allowed (10% of 50): half the weight, then the other half next day.
    assert [h["A"] for h in run.held] == [pytest.approx(0.5), pytest.approx(1.0),
                                          pytest.approx(1.0)]  # fmt: skip
    assert run.capped == 1 and run.max_fill_share == pytest.approx(0.2)
    assert [t.quantity for t in run.trades] == [pytest.approx(5.0), pytest.approx(5.0)]
    thin = _market({"A": [100.0] * 4}, {"A": [20.0] * 4})  # 2 shares a day: every fill capped
    slow = simulate(thin, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert slow.capped == 3 and slow.held[-1]["A"] == pytest.approx(0.6)


def test_a_policy_that_holds_the_drifted_weight_keeps_working_a_cut_fill():
    # Buy and hold returns the drifted weights at each time. Before #1414, that dropped the rest
    # of its first buy, and it held half of A and half cash for ever.
    m = _market({"A": [100.0, 100.0, 110.0, 110.0]}, {"A": [50.0] * 4})
    run = simulate(m, buy_and_hold(["A"]), FREE, 1000.0)
    assert [h["A"] for h in run.held] == [pytest.approx(0.5), pytest.approx(1.0),
                                          pytest.approx(1.0)]  # fmt: skip
    assert run.returns[1] == pytest.approx(0.1) and run.capped == 1
    # A policy that sets a new weight replaces the rest of the cut fill with that weight.
    cut = simulate(m, lambda n, _w: {"A": 1.0 if n == m.times[0] else 0.4}, FREE, 1000.0)
    assert [h["A"] for h in cut.held] == [pytest.approx(0.5), pytest.approx(0.4),
                                          pytest.approx(0.4)]  # fmt: skip


def test_a_sell_out_is_capped_too_and_a_delisting_exit_is_not():
    m = _market({"A": [100.0] * 4}, {"A": [1000.0, 50.0, 50.0, 50.0]})
    run = simulate(m, lambda n, _w: {"A": 1.0} if n == m.times[0] else {}, FREE, 1000.0)
    assert [h.get("A", 0.0) for h in run.held] == [pytest.approx(1.0), pytest.approx(0.5),
                                                   pytest.approx(0.0)]  # fmt: skip
    gone = _market({"A": [100.0] * 3, "B": [10.0] * 3}, {"A": [1000.0, 1.0, 1.0]})
    del gone.closes["A"][gone.times[2]]  # A stops trading after its second day
    out = simulate(gone, lambda n, _w: {"A": 1.0} if n == gone.times[0] else {}, FREE, 1000.0)
    assert out.held[-1] == {} and out.capped == 0  # A has no close at the end: it leaves in full


def test_a_bar_with_no_volume_is_not_capped_and_is_counted():
    m = _market({"A": [100.0] * 3}, {"A": [0.0, 0.0, 0.0]})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    assert run.held[0] == {"A": 1.0} and run.unvolumed == 1 and run.max_fill_share == 0.0


def test_each_fill_at_a_bar_with_no_volume_is_counted():
    m = _market({"A": [100.0] * 4}, {"A": [0.0] * 4})
    flip = simulate(m, lambda n, _w: {"A": 1.0 if n.day % 2 else 0.5}, FREE, 1000.0)
    assert flip.unvolumed == 3  # one fill on each of the three days, none capped


def test_liquidity_skips_bars_before_a_ticker_s_first_volume():
    m = _market({"A": [100.0, 100.0, 100.0]})
    later_vol = replace(m, volumes={"A": {m.times[1]: 1000.0}})
    run = simulate(_uncapped(m), lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    # Day 0 has no volume yet (pos == 0); day 1 sees 1000.0 (10 shares / 1000 = 0.01).
    out = liquidity(run, later_vol, 1000.0)
    assert out["max share of daily volume"].value == pytest.approx(0.01)


def test_report_merges_crisis_comovement_conditions_and_inverse_volatility():
    from open_familyoffice.evaluation.stats.stress import INVERSE_VOLATILITY, excess_runs, report

    start = datetime(2020, 2, 10, 21, tzinfo=UTC)
    n = conditions.FIRST + 10
    a = [100.0 + (i % 5) * 2.0 - (i % 3) for i in range(n)]
    b = [50.0 + (i % 4) * 1.5 - (i % 2) for i in range(n)]
    m = _market({"A": a, "B": b}, start=start)
    run = simulate(m, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
    factor = Source("fred", "VIXCLS")
    at = datetime(2030, 1, 1, tzinfo=UTC)
    levels = [
        {"time": t.isoformat(), "seen_at": t.isoformat(), "values": {"value": 15.0 + (i % 7)}}
        for i, t in enumerate(m.times)
    ]
    out = report(run, m, {factor: levels}, at, Settings(FREE, conditions=(factor,), vol_window=5))
    assert "max gross exposure" in out
    assert f"{CRISES[2][0]}: co-movement" in out
    assert INVERSE_VOLATILITY not in out  # after tax: the judge phase adds it (#3196)
    assert INVERSE_VOLATILITY in excess_runs(run, m, Settings(FREE, vol_window=5))
    assert "paths: median drawdown" in out
    assert any(k.startswith("mixture condition") for k in out)
