"""Tests for the Taleb–Douady crisis-window fragility probe (#448)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.evaluation.harness import Market, Settings, evaluate, simulate
from open_familyoffice.evaluation.stats.fragility import (
    DELTAS,
    FLOOR,
    for_portfolio,
    scale_market,
    scale_records,
)
from open_familyoffice.portfolios import evaluate_portfolio
from open_familyoffice.site import labels
from open_familyoffice.units import Holding, Portfolio, Registry, Source
from tests.test_harness import FREE, _registry

GFC_START = datetime(2008, 8, 25, 21, tzinfo=UTC)


def _bars(start: datetime, closes: list[float], splits: dict[int, float] | None = None):
    out = []
    for i, c in enumerate(closes):
        t = (start + timedelta(days=i)).isoformat()
        vals = {"Open": c * 0.99, "High": c * 1.01, "Low": c * 0.98, "Close": c}
        if splits and i in splits:
            vals["Splits"] = splits[i]
        out.append({"time": t, "seen_at": t, "values": vals})
    return out


def _gfc_setup(closes: list[float]):
    reg, s = _registry(["AAA"])
    s = replace(s, leverage=1.0)
    reg = Registry(reg.datasets, reg.tickers, {"s": s}, {})
    src = Source("prices", "AAA")
    records = {src: _bars(GFC_START, closes)}
    at = GFC_START + timedelta(days=len(closes) + 1)
    return reg, s, records, at


def test_short_option_is_fragile_trend_is_convex_and_buy_and_hold_is_near_linear():
    # Pre-crisis calm (7 days before 2008-09-01), then steady -3%/day crisis slide for 16 days.
    closes = [100.0 + 0.2 * i for i in range(7)]
    for _ in range(16):
        closes.append(closes[-1] * 0.97)
    reg, s, records, at = _gfc_setup(closes)

    def buy_and_hold(_data, _now):
        return {"AAA": 1.0}

    def short_option(data, _now):
        # Earns small gains in calm markets, but increases exposure when losses breach the strike.
        bars = data.ticker("AAA")
        if len(bars) < 5:
            return {"AAA": 0.2}
        drop = bars[-1].values["Close"] / bars[-5].values["Close"] - 1.0
        return {"AAA": 1.0 if drop < -0.13 else 0.2}

    def trend_following(data, _now):
        # Scales position proportionally with trailing trend (classic CTA convexity).
        bars = data.ticker("AAA")
        if len(bars) < 4:
            return {}
        move = bars[-1].values["Close"] / bars[-4].values["Close"] - 1.0
        return {"AAA": max(-1.0, min(1.0, move * 5.0))}

    bh = evaluate(reg, records, s, buy_and_hold, at, Settings(FREE))
    short_opt = evaluate(reg, records, s, short_option, at, Settings(FREE))
    trend = evaluate(reg, records, s, trend_following, at, Settings(FREE))

    key = "the financial crisis (Δ=0.5): fragility"
    small = "the financial crisis (Δ=0.25): fragility"
    assert small in bh.metrics and key in bh.metrics
    assert abs(bh.metrics[key].value) < 0.02
    assert short_opt.metrics[key].value < -0.05
    # Global step (0.5) exposes stronger fragility than local step (0.25).
    assert short_opt.metrics[key].value < short_opt.metrics[small].value
    assert trend.metrics[key].value > 0.02
    assert labels.text(key, short_opt.metrics[key].value).startswith("-")
    assert labels.text(key, trend.metrics[key].value).startswith("+")


def test_policy_sees_only_scaled_past_and_outside_crises_emits_no_fragility():
    closes = [100.0] * 7 + [100.0 * (0.96**i) for i in range(1, 12)]
    reg, s, records, at = _gfc_setup(closes)
    seen_last_closes: list[float] = []

    def recorder(data, now):
        bars = data.ticker("AAA")
        if now.strftime("%Y-%m-%d") == "2008-09-10":
            seen_last_closes.append(bars[-1].values["Close"])
        return {"AAA": 1.0}

    evaluate(reg, records, s, recorder, at, Settings(FREE))
    # Unscaled initial run + 1.0 baseline + (0.75, 1.25, 0.5, 1.5) -> exact 10-day scaled closes.
    expected = sorted(100.0 * ((1.0 - 0.04 * sc) ** 10) for sc in (1.0, 0.75, 1.25, 0.5, 1.5))
    assert sorted(set(seen_last_closes)) == pytest.approx(expected)
    # Crisis end date (2009-03-31) is inclusive.
    end_start = datetime(2009, 3, 30, 21, tzinfo=UTC)
    end_recs = {Source("prices", "AAA"): _bars(end_start, [100.0, 95.0, 92.0])}
    at_end = evaluate(
        reg, end_recs, s, lambda _d, _n: {"AAA": 1.0}, end_start + timedelta(days=5), Settings(FREE)
    )
    assert "the financial crisis (Δ=0.5): fragility" in at_end.metrics
    # Outside any crisis window (2015), no fragility metrics are emitted.
    calm_start = datetime(2015, 6, 1, 21, tzinfo=UTC)
    calm_recs = {Source("prices", "AAA"): _bars(calm_start, [100.0 + i for i in range(20)])}
    calm = evaluate(
        reg,
        calm_recs,
        s,
        lambda _d, _n: {"AAA": 1.0},
        calm_start + timedelta(days=25),
        Settings(FREE),
    )
    assert not any(k.endswith(": fragility") for k in calm.metrics)


def test_scale_market_and_scale_records_handle_splits_highs_lows_and_floor():
    t0 = datetime(2008, 8, 31, 21, tzinfo=UTC)
    times = [t0 + timedelta(days=i) for i in range(4)]
    m = Market(
        times,
        {
            "A": {times[0]: 100.0, times[1]: 50.0, times[2]: 10.0, times[3]: 10.0},
            "LATE": {times[2]: 20.0},
        },
        {"A": {}, "LATE": {}},
        {"A": {}, "LATE": {}},
        highs={"A": {times[0]: 102.0, times[1]: 55.0}},
        lows={"A": {times[0]: 98.0, times[1]: 45.0}},
    )
    same = scale_market(m, 0, 3, 1.0)
    assert same.closes["A"] == m.closes["A"] and same.highs is m.highs
    assert scale_market(m, 1, 2, 1.0).times == times[1:3]
    # Move -50% at scale 1.5 -> 1 + 1.5 * (-0.5) = 0.25 -> 25.0; -80% at 1.5 -> clamped to FLOOR.
    scaled = scale_market(m, 0, 3, 1.5)
    assert scaled.closes["A"][times[0]] == 100.0
    assert scaled.closes["A"][times[1]] == pytest.approx(25.0)
    assert scaled.highs["A"][times[1]] == pytest.approx(55.0 * (25.0 / 50.0))
    assert scaled.lows["A"][times[1]] == pytest.approx(45.0 * (25.0 / 50.0))
    assert scaled.closes["A"][times[2]] == pytest.approx(25.0 * FLOOR)
    assert scaled.closes["LATE"] == {times[2]: 20.0}
    assert "LATE" not in scaled.highs and "LATE" not in scaled.lows

    # Split-adjusted record scaling keeps pre-crisis bars, trims post-crisis, leaves extras intact.
    src, other = Source("prices", "A"), Source("fred", "DTB3")
    lines = [
        {
            "time": "2008-08-31T21:00:00+00:00",
            "seen_at": "2008-08-31T21:00:00+00:00",
            "values": {"Close": 100.0, "High": 102.0},
        },
        {
            "time": "2008-09-01T21:00:00+00:00",
            "seen_at": "2008-09-01T21:00:00+00:00",
            "values": {"Close": 55.0, "High": 60.0, "Splits": 2.0},
        },
        {"time": "2008-09-02T21:00:00+00:00", "seen_at": "2008-09-02T21:00:00+00:00", "values": {}},
        {
            "time": "2009-05-01T21:00:00+00:00",
            "seen_at": "2009-05-01T21:00:00+00:00",
            "values": {"Close": 99.0},
        },
    ]
    extra_lines = [
        {
            "time": "2008-09-01T21:00:00+00:00",
            "seen_at": "2008-09-01T21:00:00+00:00",
            "values": {"value": 2.0},
        }
    ]
    assert scale_records({src: lines}, {src}, "2008-09-01", "2009-03-31", 1.0)[src] is lines
    got = scale_records({src: lines, other: extra_lines}, {src}, "2008-09-01", "2009-03-31", 1.5)
    assert got[other] is extra_lines
    assert len(got[src]) == 3  # 2009-05-01 trimmed
    assert got[src][0] is lines[0]
    # Split 2:1 with Close 55 -> split-adjusted +10% move -> scaled +15% -> 100 * 1.15 / 2 = 57.5.
    assert got[src][1]["values"]["Close"] == pytest.approx(57.5)
    assert got[src][1]["values"]["High"] == pytest.approx(60.0 * (57.5 / 55.0))
    assert got[src][1]["values"]["Splits"] == 2.0
    assert got[src][2] is lines[2]
    # Sub-$1 closes still scale cleanly (raw <= 0 guard must not catch penny prices).
    penny = _bars(datetime(2008, 8, 31, 21, tzinfo=UTC), [0.5, 0.4])
    got_penny = scale_records({src: penny}, {src}, "2008-09-01", "2009-03-31", 1.5)[src]
    assert got_penny[1]["values"]["Close"] == pytest.approx(0.35)
    # A series whose first bar is inside the crisis window anchors without failing.
    in_only = scale_records({src: lines[1:2]}, {src}, "2008-09-01", "2009-03-31", 1.5)
    assert in_only[src][0] is lines[1]


def test_portfolio_evaluation_reports_crisis_fragility():
    closes = [100.0 + 0.1 * i for i in range(7)] + [100.0 * (0.98**i) for i in range(1, 15)]
    reg, s, records, at = _gfc_setup(closes)
    s = replace(s, horizon="monthly")
    p = Portfolio("p", "P", "D", "prelive", (Holding("s", None),))
    reg = Registry(reg.datasets, reg.tickers, {"s": s}, {"p": p})
    calls: list[datetime] = []

    def hold(_d, now):
        calls.append(now)
        return {"AAA": 1.0}

    ev = evaluate_portfolio(reg, records, p, {"s": hold}, at, Settings(FREE))
    for delta in DELTAS:
        key = f"the financial crisis (Δ={delta:g}): fragility"
        assert key in ev.metrics and abs(ev.metrics[key].value) < 0.02
    assert any(c.name == "position" and c.passed for c in ev.checks)
    # Monthly horizon acts once in Aug + once in Sep for main, alone, and each of the 5 probes.
    assert len(calls) == 14
    assert for_portfolio is not None
    assert simulate is not None


def test_a_ticker_that_ended_before_a_crisis_doesnt_stop_its_probe():
    from tests.test_harness import _live

    reg, s = _registry(["AAA", "GONE"])
    start = datetime(2020, 1, 1, 21, tzinfo=UTC)  # the Covid crash runs from 2020-02-01
    records = {
        Source("prices", "AAA"): _bars(start, [100.0 + i for i in range(150)]),
        Source("prices", "GONE"): _bars(start, [50.0] * 6),
    }  # delisted on day 5
    result = evaluate(reg, records, s, _live, start + timedelta(days=151), Settings(FREE))
    # The crisis market holds no GONE close. The rule leaves GONE out, so nothing asks for it.
    assert "the Covid crash (Δ=0.5): fragility" in result.metrics


def test_a_crisis_policy_drops_a_target_with_no_close_in_the_crisis_market():
    from open_familyoffice.evaluation.stats.fragility import priced

    t = datetime(2020, 2, 3, 21, tzinfo=UTC)
    sm = Market([t], {"AAA": {t: 1.0}, "GONE": {}}, {"AAA": {}, "GONE": {}}, {})
    asked = []
    pol = priced(sm, lambda now, w: asked.append((now, w)) or {"AAA": 0.5, "GONE": 0.5})
    assert pol(t, {"AAA": 0.1}) == {"AAA": 0.5}
    assert asked == [(t, {"AAA": 0.1})]  # the policy sees the time and the drifted weights


def test_the_probe_reruns_with_the_settings_maker_orders(monkeypatch):
    from open_familyoffice.evaluation import harness

    reg, s, records, at = _gfc_setup([100.0 - i for i in range(20)])
    makers, run = [], harness.simulate

    def seen(*args, **kwargs):
        makers.append(kwargs.get("maker"))
        return run(*args, **kwargs)

    monkeypatch.setattr(harness, "simulate", seen)
    evaluate(reg, records, s, lambda _d, _n: {"AAA": 1.0}, at, Settings(FREE, maker=True))
    assert makers.count(True) > 1  # the main run, and each crisis rerun too


def test_a_portfolios_crisis_rerun_acts_at_its_finest_members_horizon(monkeypatch):
    from open_familyoffice.evaluation import harness
    from open_familyoffice.evaluation.stats import fragility

    closes = [100.0 + 0.1 * i for i in range(7)] + [100.0 * (0.98**i) for i in range(1, 15)]
    reg, s, records, at = _gfc_setup(closes)
    s = replace(s, horizon="monthly")
    p = Portfolio("p", "P", "D", "prelive", (Holding("s", None),))
    reg = Registry(reg.datasets, reg.tickers, {"s": s}, {"p": p})
    m = harness.market({"AAA": records[Source("prices", "AAA")]}, at)
    horizons = []
    monkeypatch.setattr(fragility, "probe", lambda _run, sm, sr, _src, rerun: rerun(sm, sr) and {})
    monkeypatch.setattr(harness, "simulate", lambda *a, **_k: horizons.append(a[4:]) or "run")
    fragility.for_portfolio("run", m, records, reg, p, {"s": lambda _d, _n: {"AAA": 1.0}},
                            Settings(FREE))  # fmt: skip
    assert horizons == [("monthly",)]
