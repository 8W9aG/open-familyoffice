"""Each member of a portfolio decides at its own horizon, not at every act (#3552).

Between its decisions, its book drifts with its tickers' fill prices (#2068).
"""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import portfolios
from open_familyoffice.evaluation.harness import Settings, simulate
from open_familyoffice.portfolios import combined, portfolio_market, simulated_portfolio
from open_familyoffice.schedule import period
from open_familyoffice.sizing.weights import drift
from open_familyoffice.units import SHARED_POOL, Source
from tests.test_harness import FREE
from tests.test_portfolios import _world

START = datetime(2026, 1, 30, tzinfo=UTC)
HOURS = [START + timedelta(hours=h) for h in range(24 * 32)]  # into March, so 3 months
END = HOURS[-1] + timedelta(days=2)


def _mixed(slow="monthly", fast="hourly", **changes):
    """A portfolio of ``a``, the fast member, and ``b``, the slow one, on hourly bars."""
    reg, p, _ = _world(weights=(0.5, 0.5))
    reg.strategies["a"] = replace(reg.strategies["a"], horizon=fast)
    reg.strategies["b"] = replace(reg.strategies["b"], horizon=slow)
    lines = [{"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
              "values": {"Close": 100.0 + i % 7}} for i, t in enumerate(HOURS)]  # fmt: skip
    return reg, replace(p, **changes), {Source("prices", t): lines for t in ("AAA", "BBB")}


def _deciding(calls):
    """Targets that change at every hour, and that note each time they are asked for."""

    def of(sid, ticker):
        def targets(_data, now):
            calls[sid].append(now)
            return {ticker: ((now - START) // timedelta(hours=1) % 10 + 1) / 10}

        return targets

    return {"a": of("a", "AAA"), "b": of("b", "BBB")}


def _firsts(times, horizon):
    """The first of ``times`` in each period of ``horizon``."""
    out = {}
    for t in times:
        out.setdefault(period(t, horizon), t)
    return list(out.values())


def test_a_monthly_member_of_an_hourly_portfolio_decides_at_the_first_act_of_each_month():
    reg, p, records = _mixed()
    calls = {"a": [], "b": []}
    policy = combined(reg, p, records, _deciding(calls))
    out = {t: policy(t, {}) for t in HOURS}
    assert calls["a"] == HOURS
    assert calls["b"] == _firsts(HOURS, "monthly")
    assert len(calls["b"]) == 3
    slow = [out[t]["BBB"] for t in HOURS]
    changed = [t for t, was, now in zip(HOURS[1:], slow, slow[1:], strict=False) if was != now]
    assert changed and set(changed) <= set(calls["b"])  # held in between, at the same weight
    first = calls["b"][1]
    assert out[first]["BBB"] == pytest.approx(
        0.5 * ((first - START) // timedelta(hours=1) % 10 + 1) / 10)  # fmt: skip


@pytest.mark.parametrize(("slow", "fast"), [("quarterly", "monthly"), ("weekly", "daily")])
def test_each_member_keeps_its_own_horizon(slow, fast):
    reg, p, records = _mixed(slow, fast)
    calls = {"a": [], "b": []}
    policy = combined(reg, p, records, _deciding(calls))
    for t in HOURS:
        policy(t, {})
    assert (calls["a"], calls["b"]) == (_firsts(HOURS, fast), _firsts(HOURS, slow))


def test_with_no_closes_the_portfolio_holds_the_monthly_member_at_its_target_weight():
    reg, p, records = _mixed()
    calls = {"a": [], "b": []}
    settings = Settings(FREE)
    m, records, _ = portfolio_market(reg, records, p, END, settings)
    run = simulate(m, combined(reg, p, records, _deciding(calls)), FREE, 100_000.0, "hourly")
    assert calls["b"] == _firsts(m.times[:-1], "monthly")
    weights = {}
    for t, held in zip(m.times[:-1], run.held, strict=True):
        weights.setdefault(period(t, "monthly"), set()).add(round(held["BBB"], 12))
    assert all(len(ws) == 1 for ws in weights.values())  # its target, undrifted


def test_the_monthly_members_book_drifts_with_its_closes_between_its_decisions():
    reg, p, records = _mixed()
    calls = {"a": [], "b": []}
    closes = {"BBB": {t: 100.0 + i % 7 for i, t in enumerate(HOURS)}}
    policy = combined(reg, p, records, _deciding(calls), closes=closes)
    out = {t: policy(t, {}) for t in HOURS}
    asks = calls["b"]
    for t in HOURS:
        ask = max(a for a in asks if a <= t)
        set_at = ((ask - START) // timedelta(hours=1) % 10 + 1) / 10
        book = drift({"BBB": set_at}, {"BBB": closes["BBB"][ask]}, {"BBB": closes["BBB"][t]})
        assert out[t]["BBB"] == pytest.approx(0.5 * book["BBB"])
    held = [out[t]["BBB"] for t in HOURS if asks[0] <= t < asks[1]]
    assert len(set(held)) == 7  # it moves with the 7 prices of the month, not only at its asks


def test_the_drift_moves_the_run_of_a_mixed_portfolio_only():
    reg, p, records = _mixed()
    m, records, _ = portfolio_market(reg, records, p, END, Settings(FREE))

    def turnover(closes):
        policy = combined(reg, p, records, _deciding({"a": [], "b": []}), closes=closes)
        return simulate(m, policy, FREE, 100_000.0, "hourly").turnover

    assert turnover(m.closes) != pytest.approx(turnover(None))
    reg.strategies["b"] = replace(reg.strategies["b"], horizon="hourly")
    assert turnover(m.closes) == pytest.approx(turnover(None))  # each member decides each hour


def test_the_recorded_run_asks_the_member_as_often_as_its_run_alone():
    reg, p, records = _mixed()
    calls = {"a": [], "b": []}
    sim = simulated_portfolio(reg, records, p, _deciding(calls), END, Settings(FREE))
    due = _firsts(calls["a"][: len(sim.run.times)], "monthly")
    assert calls["b"][: 2 * len(due)] == due * 2  # in the portfolio, then alone


def test_a_shared_pool_reads_the_held_targets_as_the_members_demand():
    reg, p, records = _mixed(weighting=SHARED_POOL, holdings=tuple(
        replace(h, weight=None) for h in _world()[1].holdings))  # fmt: skip
    asked = {}
    policy = combined(reg, p, records, _deciding({"a": [], "b": []}), asked=asked)
    for t in HOURS:
        policy(t, {})
    assert len({asked[t]["b"] for t in HOURS if t.month == 2}) == 1
    assert len({asked[t]["a"] for t in HOURS if t.month == 2}) == 10


def test_a_member_that_is_due_gets_the_drifted_weights(monkeypatch):
    reg, p, records = _mixed()
    given = []

    def policy_of(_registry, strategy, *_args, **_kwargs):
        def policy(now, drifted):
            given.append((strategy.id, now, drifted))
            return {}

        return policy

    monkeypatch.setattr(portfolios, "strategy_policy", policy_of)
    policy = combined(reg, p, records, _deciding({"a": [], "b": []}))
    first, second = {"AAA": 0.25}, {"AAA": 0.5}
    policy(HOURS[0], first)
    policy(HOURS[1], second)
    assert given == [("a", HOURS[0], first), ("b", HOURS[0], first), ("a", HOURS[1], second)]


def test_a_windowed_weighting_reads_each_tickers_closes_with_its_own_delay(monkeypatch):
    reg, p, records = _mixed(weighting="inverse_volatility", window=5)
    delays = {"AAA": timedelta(minutes=1), "BBB": timedelta(minutes=2)}
    monkeypatch.setattr(portfolios, "_ticker_delays", lambda *_: delays)
    read = []

    def feed(_records, _now, delay=None):
        read.append(delay)
        return []

    combined(reg, p, records, _deciding({"a": [], "b": []}), feed=feed)(HOURS[0], {})
    assert [d for d in read if d is not None] == list(delays.values())
