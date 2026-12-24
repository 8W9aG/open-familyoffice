"""A run's capacity under square-root impact (#1382)."""

import math
import statistics
from dataclasses import replace
from datetime import UTC, datetime, time, timedelta

import pytest

from open_familyoffice.costs.matching import Trade
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.harness import Market, Settings, simulate
from open_familyoffice.evaluation.stats import stress
from open_familyoffice.fees import capacity
from open_familyoffice.fees.impact import Impact
from tests.test_harness import FREE

DAY0 = datetime(2024, 1, 1, 21, tzinfo=UTC)
CAPITAL = 10_000.0
VOLUME = 1e6
DAYS = 26
# Closes that move by +1% and −1% in turn, so σ is known.
CLOSES = [100.0 * (1.01 if i % 2 else 1.0) for i in range(DAYS)]


def _market(times=None, volume=VOLUME):
    times = times or [DAY0 + timedelta(days=d) for d in range(DAYS)]
    closes = [CLOSES[i % DAYS] for i in range(len(times))]
    volumes = {"A": dict.fromkeys(times, volume)} if volume else {}
    return Market(times, {"A": dict(zip(times, closes, strict=True))}, {}, {"A": {}},
                  volumes=volumes)  # fmt: skip


def _run(m, returns, trades, bills=()):
    """A run on ``m`` with the given returns and fills, and nothing else of note."""
    base = simulate(m, lambda _n, _w: {}, FREE, CAPITAL)
    return replace(base, returns=list(returns), trades=tuple(trades), bills=list(bills))


def _buy(m, day, quantity=1000.0):
    return Trade("A", m.times[day].date(), quantity, CLOSES[day])


def _share(day, quantity):
    """Impact as a share of price, worked by hand: σ of the 20 daily returns before the day."""
    window = CLOSES[day - 21 : day]
    ratios = [b / a for a, b in zip(window, window[1:], strict=False)]
    return statistics.stdev(ratios) * math.sqrt(quantity / VOLUME)


def test_capacity_is_the_capital_where_the_scaled_fills_take_the_whole_edge():
    m = _market()
    periods, mu, day, q = DAYS - 1, 0.001, 22, 1000.0
    run = _run(m, [mu] * periods, [_buy(m, day, q)])
    # The buy against the wealth on its day, and the close at the end against the last wealth.
    opened, closed = CAPITAL * (1 + mu) ** day, CAPITAL * (1 + mu) ** periods
    d = (_share(day, q) * CLOSES[day] * q / opened
         + _share(periods, q) * CLOSES[periods] * q / closed) / periods  # fmt: skip
    assert capacity.drag(run, m, CAPITAL) == pytest.approx(d)
    out = capacity.report(run, m, CAPITAL)
    at = CAPITAL * (mu / d) ** 2
    assert out["Y=1: capacity"] == Estimate(pytest.approx(at))
    # Charge the cost step again at that capital, on the same fills scaled: no edge is left.
    k = at / CAPITAL
    cost = Impact(m, y=1.0)
    scaled = cost.share("A", m.times[day], q * k) * CLOSES[day] * q * k / (opened * k) + cost.share(
        "A", m.times[periods], q * k
    ) * CLOSES[periods] * q * k / (closed * k)
    assert mu - scaled / periods == pytest.approx(0.0, abs=1e-12)


def test_a_closed_position_pays_no_close_and_a_ruined_run_closes_nothing():
    m = _market()
    periods, day = DAYS - 1, 22
    sold = Trade("A", m.times[day + 1].date(), -1000.0, CLOSES[day + 1])
    flat = capacity.drag(_run(m, [0.0] * periods, [_buy(m, day), sold]), m, CAPITAL)
    assert flat == pytest.approx((_share(day, 1000.0) * CLOSES[day]
                                  + _share(day + 1, 1000.0) * CLOSES[day + 1]) * 1000.0
                                 / CAPITAL / periods)  # fmt: skip
    ruined = _run(m, [0.0] * (periods - 1) + [-1.0], [_buy(m, day)])
    alone = _share(day, 1000.0) * CLOSES[day] * 1000.0 / CAPITAL / periods
    assert capacity.drag(ruined, m, CAPITAL) == pytest.approx(alone)
    # Below 1 unit of wealth, the open position still pays to close: the drag scales as 1/C₀.
    small = capacity.drag(_run(m, [0.0] * periods, [_buy(m, day)]), m, 0.5)
    assert small == pytest.approx(capacity.drag(_run(m, [0.0] * periods, [_buy(m, day)]), m,
                                                 CAPITAL) * CAPITAL / 0.5)  # fmt: skip
    gone = Trade("B", m.times[day].date(), 5.0, 10.0)  # no close and no volume: nothing to charge
    assert capacity.drag(_run(m, [0.0] * periods, [gone]), m, CAPITAL) == 0.0


def test_capacity_falls_with_the_square_of_y():
    m = _market()
    out = capacity.report(_run(m, [0.001] * (DAYS - 1), [_buy(m, 22)]), m, CAPITAL)
    one = out["Y=1: capacity"].value
    assert out["Y=0.5: capacity"].value == pytest.approx(4 * one)
    assert out["Y=2: capacity"].value == pytest.approx(one / 4)
    assert set(out) == {"Y=1: capacity", "Y=0.5: capacity", "Y=2: capacity"}


def test_a_run_with_no_edge_over_bills_has_no_capacity():
    m = _market()
    trades = [_buy(m, 22)]
    losing = capacity.report(_run(m, [-0.001] * (DAYS - 1), trades), m, CAPITAL)
    assert set(losing.values()) == {Estimate(0.0)}
    level = capacity.report(_run(m, [0.001] * (DAYS - 1), trades, [0.001] * (DAYS - 1)), m,
                            CAPITAL)  # fmt: skip
    assert set(level.values()) == {Estimate(0.0)}


def test_the_edge_is_the_mean_over_bills():
    m = _market()
    trades, periods = [_buy(m, 22)], DAYS - 1
    over = capacity.report(_run(m, [0.003] * periods, trades, [0.001] * periods), m, CAPITAL)
    plain = capacity.report(_run(m, [0.002] * periods, trades), m, CAPITAL)
    # The same edge of 0.2% a period. The wealth differs, so the drag differs a little.
    ratio = capacity.drag(_run(m, [0.002] * periods, trades), m, CAPITAL) / capacity.drag(
        _run(m, [0.003] * periods, trades), m, CAPITAL)  # fmt: skip
    assert over["Y=1: capacity"].value == pytest.approx(plain["Y=1: capacity"].value * ratio**2)


def test_no_capacity_without_impact_or_periods():
    m = _market(volume=None)
    assert capacity.report(_run(m, [0.001] * (DAYS - 1), [_buy(m, 22)]), m, CAPITAL) == {}
    priced = _market()
    assert capacity.report(_run(priced, [0.001] * (DAYS - 1), []), priced, CAPITAL) == {}
    assert capacity.report(_run(priced, [], [_buy(priced, 22)]), priced, CAPITAL) == {}


def test_a_fill_is_charged_against_the_wealth_at_its_days_first_period():
    days = [DAY0 + timedelta(days=d) for d in range(DAYS)]
    times = [*days, days[-1] + timedelta(hours=1)]  # two periods start on the last day
    m = _market(times)
    trades = [_buy(m, DAYS - 1), Trade("A", days[-1].date(), -1000.0, CLOSES[DAYS - 1])]
    returns = [0.0] * (len(times) - 2) + [1.0]  # the day's first period doubles the wealth
    one = capacity.drag(_run(m, [0.0] * (len(times) - 1), trades), m, CAPITAL)
    assert one > 0
    assert capacity.drag(_run(m, returns, trades), m, CAPITAL) == pytest.approx(one)


def test_a_fill_on_the_end_bar_is_charged_against_the_last_wealth():
    # The run's last fill is on its end bar, after its last period: a day with no period start.
    m = _market()
    periods = DAYS - 1
    returns = [0.0] * (periods - 1) + [1.0]  # the last period doubles the wealth
    drag = capacity.drag(_run(m, returns, [_buy(m, periods)]), m, CAPITAL)
    # The fill pays its impact at the day's start. The open position pays again to close at
    # the end bar's time, on top of the day's order. Both are charged on the last wealth, 2 × C₀.
    impact = Impact(m, y=1.0)
    opened = impact.share("A", datetime.combine(m.times[periods].date(), time(), UTC), 1000.0)
    assert opened == pytest.approx(_share(periods, 1000.0))
    closed = impact.share("A", m.times[periods], 1000.0)
    cost = (opened + closed) * CLOSES[periods] * 1000.0 / (2 * CAPITAL)
    assert drag == pytest.approx(cost / periods)


def test_the_stress_report_carries_the_capacity():
    m, settings = _market(), Settings(FREE)
    run = simulate(m, lambda now, _w: {"A": 1.0 if now.day % 2 else 0.5}, FREE, settings.capital)
    out = stress.report(run, m, {}, datetime(2030, 1, 1, tzinfo=UTC), settings)
    assert out["Y=1: capacity"] == capacity.report(run, m, settings.capital)["Y=1: capacity"]
    assert "max share of daily volume" in out


def test_the_site_writes_a_capacity_in_whole_currency():
    from open_familyoffice.site.labels import text

    assert text("Y=1: capacity", 907_483_571.09) == "907,483,571"
