"""The stress and liquidity report on a backtest (#219)."""

import math
import re
import statistics
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.evaluation import Estimate
from open_familyoffice.harness import Market, Settings, evaluate, simulate
from open_familyoffice.stress import (
    CRISES,
    PARTICIPATION,
    crises,
    factor_changes,
    factor_share,
    leverage,
    liquidity,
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


def test_liquidity_compares_each_position_with_the_volume_known_then():
    m = _market({"A": [100.0, 200.0, 200.0]}, {"A": [40.0, 10.0, 10.0]})
    run = simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0)
    # Day 1: 10 shares against 40. Day 2: wealth 2,000 buys 10 shares, against (40 + 10)/2.
    out = liquidity(run, m, 1000.0)
    assert out["max share of daily volume"] == Estimate(pytest.approx(0.4))
    assert out["days to exit"] == Estimate(pytest.approx(0.4 / PARTICIPATION))


def test_liquidity_skips_tickers_with_no_volume_and_counts_zero_volume_as_infinite():
    m = _market({"A": [100.0, 100.0, 100.0]})
    assert liquidity(simulate(m, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), m, 1000.0) == {}
    dry = _market({"A": [100.0, 100.0, 100.0]}, {"A": [0.0, 0.0, 0.0]})
    out = liquidity(simulate(dry, lambda _n, _w: {"A": 1.0}, FREE, 1000.0), dry, 1000.0)
    assert math.isinf(out["days to exit"].value)
    cash = liquidity(simulate(dry, lambda _n, _w: {"A": 0.0}, FREE, 1000.0), dry, 1000.0)
    assert cash == {}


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


def test_a_ticker_with_no_volume_doesnt_hide_the_next_one():
    m = _market({"A": [100.0, 100.0, 100.0], "B": [10.0, 10.0, 10.0]}, {"B": [50.0, 50.0, 50.0]})
    run = simulate(m, lambda _n, _w: {"A": 0.5, "B": 0.5}, FREE, 1000.0)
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
