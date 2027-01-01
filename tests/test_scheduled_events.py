"""Scheduled-events feed and before/after rule operators (#644)."""

import math
from dataclasses import replace
from datetime import UTC, date, datetime, time, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.data.macro import fomc
from open_familyoffice.data.markets.actions import SPLIT, basis
from open_familyoffice.evaluation import harness
from open_familyoffice.rules import bartime, expr, feed, interpreter, spec
from open_familyoffice.sizing import weights as sizing_weights
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.strategies import Data, targets_for
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T_JAN01 = datetime(2024, 1, 1, 5, tzinfo=UTC)  # 00:00 EST on 1 Jan 2024
T_FOMC = datetime(2024, 1, 31, 19, tzinfo=UTC)  # 14:00 EST FOMC statement
T_UNSCHED = datetime(2024, 2, 15, 5, tzinfo=UTC)


def _rec(t: datetime, values: dict[str, float], seen: datetime | None = None) -> dict:
    return {
        "time": t.isoformat(),
        "values": values,
        "seen_at": (seen or t + timedelta(hours=1)).isoformat(),
    }


def _registry(rule: dict, parameters: dict) -> tuple[Registry, Strategy]:
    prices = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",),
                     "free", "derived")  # fmt: skip
    cal = Dataset("macro-calendar", "M", "D", "p", "https://example.org/", "free", ("daily",),
                  "free", "raw")  # fmt: skip
    tickers = {
        "SPY": Ticker("SPY", "SPY", "equities", "X", True, "USD", (Source("prices", "SPY"),))
    }
    s = Strategy(
        "fomc-test",
        "F",
        "D",
        "daily",
        "live",
        ("SPY",),
        (Source("macro-calendar", "fomc.statement"),),
        parameters=parameters,
        rule=spec.check(rule, parameters),
    )
    return Registry({"prices": prices, "macro-calendar": cal}, tickers, {"fomc-test": s}, {}), s


def test_scheduled_feed_exposes_known_future_events_and_hides_unknown_and_unscheduled():
    jan_known = T_JAN01.timestamp()
    unsched_known = (T_UNSCHED + timedelta(days=1)).timestamp()
    # Scheduled FOMC event: known Jan 1, happens Jan 31.
    # Unscheduled event: known Feb 16 (after its Feb 15 time) -> must NOT run ahead.
    # Plain bar with NO KNOWN but seen_at Jan 1, dated Feb 10 -> must NOT run ahead.
    # Revision of scheduled FOMC event on Jan 10 (KNOWN < time).
    # Stale earlier-at line and no-KNOWN Jan 5 line must not overwrite Jan 10.
    lines = [
        _rec(T_FOMC, {"scheduled": 1.0, "statement": 1.0, KNOWN: jan_known}),
        _rec(T_UNSCHED, {"scheduled": 0.0, "statement": 1.0, KNOWN: unsched_known}),
        _rec(datetime(2024, 2, 10, 5, tzinfo=UTC), {"value": 9.0}, seen=T_JAN01),
        _rec(
            T_FOMC,
            {
                "scheduled": 1.0,
                "statement": 1.0,
                "projections": 1.0,
                KNOWN: (T_JAN01 + timedelta(days=9)).timestamp(),
            },
        ),  # fmt: skip
        _rec(T_FOMC, {"scheduled": 1.0, "statement": 0.0, KNOWN: jan_known}),
        _rec(T_FOMC, {"scheduled": 1.0, "statement": 9.0}, seen=T_JAN01 + timedelta(days=4)),
    ]
    # Before Jan 1: scheduled event is not yet known -> nothing seen.
    dec31 = T_JAN01 - timedelta(seconds=1)
    assert feed.scheduled(lines, dec31) == []

    # Exactly at KNOWN (Jan 1): scheduled event IS seen even though dated Jan 31!
    # Unscheduled and no-KNOWN bars are NOT seen.
    jan1 = feed.scheduled(lines, T_JAN01)
    assert len(jan1) == 1 and jan1[0].time == T_FOMC.isoformat()
    assert jan1[0].values["statement"] == 0.0  # later line with equal KNOWN wins

    # On Jan 10: revision with higher KNOWN overwrites; older KNOWN does not revert it.
    jan10 = feed.scheduled(lines, T_JAN01 + timedelta(days=9))
    assert len(jan10) == 1 and jan10[0].values.get("projections") == 1.0

    # On Feb 10: no-KNOWN bar now has time <= now, so it appears; unscheduled still hidden.
    t_feb10 = datetime(2024, 2, 10, 5, tzinfo=UTC)
    t_feb16 = datetime(2024, 2, 16, 5, tzinfo=UTC)
    feb10 = feed.scheduled(lines, t_feb10)
    assert [b.time for b in feb10] == [T_FOMC.isoformat(), t_feb10.isoformat()]

    # On Feb 16: unscheduled event is now known.
    feb16 = feed.scheduled(lines, t_feb16)
    assert len(feb16) == 3

    # Incremental Scheduled matches stateless scheduled at every timestamp and refuses going back.
    inc = feed.Scheduled(lines, None)
    for dt in (dec31, T_JAN01, T_JAN01 + timedelta(days=9), t_feb10, t_feb16):
        assert inc.at(dt) == feed.scheduled(lines, dt)
    with pytest.raises(ValueError, match="only moves forward"):
        inc.at(T_JAN01)


def test_incremental_scheduled_caches_per_series_and_falls_back_when_going_back(monkeypatch):
    a = [_rec(T_FOMC, {"scheduled": 1.0, KNOWN: T_JAN01.timestamp()})]
    b = [_rec(T_FOMC + timedelta(days=30), {"scheduled": 1.0, KNOWN: T_JAN01.timestamp()})]
    built, fallbacks = [], []
    real_cls, real_fn = feed.Scheduled, feed.scheduled
    monkeypatch.setattr(feed, "Scheduled", lambda r, d: built.append(1) or real_cls(r, d))
    monkeypatch.setattr(feed, "scheduled", lambda *x: fallbacks.append(1) or real_fn(*x))

    read = feed.incremental_scheduled()
    later = T_JAN01 + timedelta(days=10)
    earlier = T_JAN01 + timedelta(days=2)
    assert read(a, later, None) == real_fn(a, later, None)
    assert read(a, later, None) == real_fn(a, later, None)
    assert read(b, later, None) == real_fn(b, later, None)
    assert len(built) == 2 and not fallbacks
    assert read(a, earlier, None) == real_fn(a, earlier, None)
    assert len(fallbacks) == 1


def test_lazy_routes_only_scheduled_datasets_ahead():
    ev_src = Source("macro-calendar", "fomc.statement")
    px_src = Source("yahoo-finance", "SPY")
    known = T_JAN01.timestamp()
    # Even if a price dataset bar carries KNOWN before its time, Lazy keeps it on Basis (<= now).
    records = {
        ev_src: [_rec(T_FOMC, {"scheduled": 1.0, KNOWN: known})],
        px_src: [_rec(T_FOMC, {"Close": 500.0, KNOWN: known})],
    }
    now = T_JAN01 + timedelta(days=5)
    lazy = feed.Lazy(records, now, feed.incremental(), {}, events=feed.incremental_scheduled())
    assert len(lazy[ev_src]) == 1 and lazy[ev_src][0].time == T_FOMC.isoformat()
    assert lazy[px_src] == []  # non-scheduled dataset never runs ahead of now


def test_before_and_after_match_hand_counted_hours_and_field_filters():
    bars = [
        Bar(T_FOMC.isoformat(), {"statement": 1.0, "projections": 0.0}),
        Bar((T_FOMC + timedelta(days=49)).isoformat(), {"statement": 1.0, "projections": 1.0}),
    ]
    all_stamps = bartime.event_stamps(bars)
    proj_stamps = bartime.event_stamps(bars, "projections")
    assert len(all_stamps) == 2 and len(proj_stamps) == 1

    # Hand-counted hours around T_FOMC = 2024-01-31T19:00:00+00:00 with span = 24h.
    # before checks (now, now + 24h].
    assert not bartime.in_window(all_stamps, T_FOMC - timedelta(hours=24, seconds=1), 24.0)
    assert bartime.in_window(all_stamps, T_FOMC - timedelta(hours=24), 24.0)
    assert bartime.in_window(all_stamps, T_FOMC - timedelta(hours=12), 24.0)
    assert bartime.in_window(all_stamps, T_FOMC - timedelta(seconds=1), 24.0)
    assert not bartime.in_window(all_stamps, T_FOMC, 24.0)  # event AT now is not before

    # after checks (now - 24h, now].
    assert not bartime.in_window(all_stamps, T_FOMC - timedelta(seconds=1), 24.0, after=True)
    assert bartime.in_window(all_stamps, T_FOMC, 24.0, after=True)  # event AT now counts
    assert bartime.in_window(all_stamps, T_FOMC + timedelta(hours=23, minutes=59), 24.0, after=True)
    assert not bartime.in_window(all_stamps, T_FOMC + timedelta(hours=24), 24.0, after=True)


def test_spec_validation_expr_parsing_and_interpreter_lag_and_missing_series():
    params = {"lead": 24, "half": 0.5, "bad": 0, "neg": -2, "nan": math.nan}
    before_node = expr.parse("before(macro-calendar, fomc.statement, lead)")
    assert before_node == {
        "before": {"dataset": "macro-calendar", "symbol": "fomc.statement", "hours": "lead"}
    }
    after_node = expr.parse("after(macro-calendar, fomc.statement, lead, projections)")
    assert after_node == {
        "after": {
            "dataset": "macro-calendar",
            "symbol": "fomc.statement",
            "hours": "lead",
            "field": "projections",
        }
    }
    spec.node(before_node, params, "when")
    spec.node(after_node, params, "when")
    # Sub-hour positive windows (0 < hours <= 1) are valid.
    spec.node(
        {"before": {"dataset": "macro-calendar", "symbol": "fomc.statement", "hours": "half"}},
        params,
        "when",
    )
    for bad in ("bad", "neg", "nan"):
        with pytest.raises(spec.SpecError, match="must be positive"):
            spec.node(
                {"before": {"dataset": "macro-calendar", "symbol": "fomc.statement", "hours": bad}},
                params,
                "when",
            )

    # Test lag(before(...), 1) fallback to price bar timestamps, Short on insufficient bars,
    # and missing event series returning 0.0.
    reg, _ = _registry(
        {
            "score": {"price": {}},
            "when": before_node,
            "sizing": {"weights": "equal", "side": "long"},
        },
        {"lead": 24},
    )
    spy_src = Source("prices", "SPY")
    ev_src = Source("macro-calendar", "fomc.statement")
    px = [
        Bar((T_FOMC - timedelta(hours=48)).isoformat(), {"Close": 480.0}),
        Bar((T_FOMC - timedelta(hours=12)).isoformat(), {"Close": 485.0}),
        Bar((T_FOMC + timedelta(hours=12)).isoformat(), {"Close": 490.0}),
    ]
    ev = [Bar(T_FOMC.isoformat(), {"statement": 1.0, "projections": 0.0})]
    data = Data(reg, {spy_src: px, ev_src: ev})
    ctx = interpreter.Context(data, ["SPY"], {"lead": 24, "one": 1, "five": 5}, ticker="SPY")
    # ctx.now is None -> falls back to last price bar (T_FOMC + 12h): not before, IS after.
    assert interpreter.value(before_node, ctx) == 0.0
    assert interpreter.value({"after": before_node["before"]}, ctx) == 1.0
    # field filter skips bars where the named field is 0 (projections == 0.0 on T_FOMC).
    assert interpreter.value(after_node, ctx) == 0.0
    # lag 1 -> price bar at T_FOMC - 12h: IS before!
    lagged = {"lag": {"of": before_node, "bars": "one"}}
    assert interpreter.value(lagged, ctx) == 1.0
    # lag 5 -> past available price bars -> Short.
    with pytest.raises(interpreter.Short):
        interpreter.value({"lag": {"of": before_node, "bars": "five"}}, ctx)
    # Missing series -> 0.0.
    empty = interpreter.Context(Data(reg, {spy_src: px}), ["SPY"], {"lead": 24}, ticker="SPY",
                                now=T_FOMC - timedelta(hours=12))  # fmt: skip
    assert interpreter.value(before_node, empty) == 0.0
    assert sizing_weights._basis("SPY", 5.0, 2.0, ctx, {"weights": "equal", "side": "long"}) == 1.0
    assert sizing_weights._basis("SPY", 5.0, 2.0, ctx, {"weights": "score", "side": "long"}) == 3.0


def test_harness_and_tick_act_on_scheduled_fomc_statement_without_lookahead(tmp_path):
    rule = {
        "score": {"price": {}},
        "when": {
            "before": {
                "dataset": "macro-calendar",
                "symbol": "fomc.statement",
                "hours": "lead",
                "field": "statement",
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    reg, s = _registry(rule, {"lead": 24})
    # Scheduled meetings: 31 Jan 2024 and 29 Jan 2025 (each known 1 Jan of its year).
    # Unscheduled meeting on 15 Feb 2024 is known Feb 16 and never seen ahead.
    meetings = [
        fomc.Meeting(date(2024, 1, 30), date(2024, 1, 31), True, False, None, time(14, 0)),
        fomc.Meeting(date(2024, 2, 15), date(2024, 2, 15), False, False, None, None),
        fomc.Meeting(date(2025, 1, 28), date(2025, 1, 29), True, False, None, time(14, 0)),
    ]
    ev_bars = fomc.bars(meetings, "statement")
    store = Store(tmp_path)
    ev_src, px_src = Source("macro-calendar", "fomc.statement"), Source("prices", "SPY")
    store.record(ev_src, ev_bars, datetime(2026, 1, 1, tzinfo=UTC))

    # Daily bars stamped at 21:00 UTC (16:00 EST close):
    # - 2024-01-30 21:00 UTC is 22h before 2024-01-31 19:00 UTC -> IN (now, now + 24h] -> HOLD!
    # - 2024-01-29 21:00 UTC is 46h before -> cash.
    # - 2024-02-14 21:00 UTC is 8h before unscheduled Feb 15 -> NOT known -> cash.
    # - 2024-12-31 21:00 UTC: 2025 meeting NOT known until Jan 1 2025 -> cash.
    days = [date(2024, 1, 29), date(2024, 1, 30), date(2024, 1, 31),
            date(2024, 2, 14), date(2024, 2, 15), date(2024, 12, 31)]  # fmt: skip
    px_bars = [Bar(datetime(d.year, d.month, d.day, 21, tzinfo=UTC).isoformat(),
                   {"Close": 500.0 + i}) for i, d in enumerate(days)]  # fmt: skip
    store.record(px_src, px_bars, datetime(2024, 1, 1, tzinfo=UTC))

    records = {px_src: store.records(px_src), ev_src: store.records(ev_src)}
    targets = targets_for(s)
    assert targets is not None
    policy = harness.strategy_policy(reg, s, records, targets, feed=basis)
    assert policy(datetime(2024, 1, 29, 21, tzinfo=UTC), {}) == {}
    assert policy(datetime(2024, 1, 30, 21, tzinfo=UTC), {}) == {"SPY": 1.0}
    assert policy(datetime(2024, 1, 31, 21, tzinfo=UTC), {}) == {}
    assert policy(datetime(2024, 2, 14, 21, tzinfo=UTC), {}) == {}

    # Live tick.act_strategy also routes macro-calendar through feed.scheduled:
    # On 2024-01-30 21:00 UTC it sees the Jan 31 meeting and holds SPY.
    status = tick.act_strategy(reg, store, s, datetime(2024, 1, 30, 21, tzinfo=UTC), lambda _: None)
    assert status == "acted"
    assert store.ledger("strategies", s.id)[-1]["targets"] == {"SPY": 1.0}
    # On 2024-12-31 21:00 UTC it must NOT see the 2025 meeting (even if hours covered 30 days).
    s_wide = Strategy(
        "fomc-wide",
        "F",
        "D",
        "daily",
        "live",
        ("SPY",),
        (ev_src,),
        parameters={"lead": 24 * 40},
        rule=spec.check(rule, {"lead": 24 * 40}),
    )
    reg_wide = Registry(reg.datasets, reg.tickers, {"fomc-wide": s_wide}, {})
    assert (
        tick.act_strategy(
            reg_wide, store, s_wide, datetime(2024, 12, 31, 21, tzinfo=UTC), lambda _: None
        )
        == "acted"
    )
    assert store.ledger("strategies", s_wide.id)[-1]["targets"] == {}


AHEAD_RULE = {
    "score": {"price": {}},
    "when": {"before": {"dataset": "macro-calendar", "symbol": "fomc.statement",
                        "hours": "lead", "field": "statement"}},
    "sizing": {"weights": "equal", "side": "long"},
}  # fmt: skip


def _ahead(tmp_path):
    """A registry, a store and the two series: a meeting known on 1 Jan, and SPY's bars."""
    reg, s = _registry(AHEAD_RULE, {"lead": 24})
    meeting = fomc.Meeting(date(2024, 1, 30), date(2024, 1, 31), True, False, None, time(14, 0))
    store = Store(tmp_path)
    ev_src, px_src = Source("macro-calendar", "fomc.statement"), Source("prices", "SPY")
    store.record(ev_src, fomc.bars([meeting], "statement"), datetime(2026, 1, 1, tzinfo=UTC))
    days = [datetime(2024, 1, d, 21, tzinfo=UTC) for d in (29, 30)]
    store.record(px_src, [Bar(d.isoformat(), {"Close": 500.0}) for d in days],
                 datetime(2024, 1, 1, tzinfo=UTC))  # fmt: skip
    return reg, s, store, ev_src, px_src


def test_the_tick_gives_a_strategy_each_scheduled_event_s_first_visibility(tmp_path):
    from dataclasses import replace

    from open_familyoffice.store import vintages

    reg, s, store, ev_src, _px = _ahead(tmp_path)
    # An hourly strategy reads its prices as hourly bars, but the calendar's one series still.
    s = replace(s, rule=None, horizon="hourly")
    hourly = [Bar(datetime(2024, 1, 30, 20, tzinfo=UTC).isoformat(), {"Close": 500.0})]
    store.record(_px, hourly, datetime(2024, 1, 1, tzinfo=UTC), "hourly")
    seen = {}

    def targets(data, _now):
        seen["first"] = data.releases(ev_src)
        return {}

    now = datetime(2024, 1, 30, 21, tzinfo=UTC)
    assert tick.act_strategy(reg, store, s, now, lambda _id: targets) == "acted"
    lines = store.records(ev_src)
    assert seen["first"] == vintages.released(lines, timedelta(0), True)
    assert seen["first"] != vintages.released(lines, timedelta(0), False)  # known ahead


def test_an_hourly_strategy_s_tick_reads_its_hourly_prices_and_the_events_daily_lines(tmp_path):
    from open_familyoffice import tick_reads

    reg, s, store, ev_src, px_src = _ahead(tmp_path)
    at = datetime(2024, 1, 30, 21, tzinfo=UTC)
    ex = datetime(2024, 1, 30, 15, tzinfo=UTC)
    bars = [Bar(ex.isoformat(), {"Close": 250.0, SPLIT: 2.0})]
    store.record(px_src, bars, datetime(2024, 1, 30, 16, tzinfo=UTC), "hourly")
    daily = tick_reads.data_at(reg, store, s, at)
    hourly = tick_reads.data_at(reg, store, replace(s, horizon="hourly"), at)
    assert daily.series[ev_src] and hourly.series[ev_src] == daily.series[ev_src]
    assert [b.values["Close"] for b in hourly.series[px_src]] == [250.0]
    assert hourly.now == at
    assert hourly.splits is not None and hourly.splits(px_src) == ((ex, 2.0),)


def test_a_portfolio_s_holdings_see_scheduled_events_ahead(tmp_path):
    from open_familyoffice.portfolios import combined
    from open_familyoffice.units import Holding, Portfolio

    reg, s, store, ev_src, px_src = _ahead(tmp_path)
    p = Portfolio("p", "P", "D", "prelive", (Holding(s.id, 1.0),), ["SPY"])
    records = {src: store.records(src) for src in (ev_src, px_src)}
    policy = combined(reg, p, records, {s.id: targets_for(s)})
    assert policy(datetime(2024, 1, 30, 21, tzinfo=UTC), {}) == {"SPY": 1.0}


def test_a_regime_portfolio_s_condition_sees_scheduled_events_ahead(tmp_path):
    from open_familyoffice.portfolios import combined
    from open_familyoffice.switching.regime import Regime
    from open_familyoffice.units import Holding, Portfolio

    reg, s, store, ev_src, px_src = _ahead(tmp_path)
    regime = Regime(s, 1, {s.id: 1.0}, {s.id: 0.0})  # the condition is the meeting ahead
    p = Portfolio("p", "P", "D", "prelive", (Holding(s.id, None),), ["SPY"],
                  weighting="regime", regime=regime)  # fmt: skip
    records = {src: store.records(src) for src in (ev_src, px_src)}
    states = {}
    policy = combined(reg, p, records, {s.id: targets_for(s)}, states=states)
    now = datetime(2024, 1, 30, 21, tzinfo=UTC)
    assert policy(now, {}) == {"SPY": 1.0}
    assert states == {now: True}  # the condition read the scheduled meeting before its time
