"""Incremental interpreter caching, vectorized forecast/window paths and shared feeds (#1036)."""

from datetime import datetime, timedelta

import numpy as np
import pytest

from open_familyoffice import portfolio_weights, portfolios
from open_familyoffice.data.markets.actions import basis
from open_familyoffice.rules import bartime, feed, interpreter, tracks
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source
from tests.test_feed import T0, _series
from tests.test_portfolios import _world
from tests.test_spec import FIT, PRICE, P, read, sized


def test_extend_track_appends_in_place_and_resets_on_replace_or_mutation():
    calls: list[int] = []

    def extract(bs):
        calls.append(len(bs))
        return [float(b.values["Close"]) for b in bs]

    history: dict[tuple[str, ...], interpreter._Track] = {}
    b0 = Bar("2024-01-01T00:00:00+00:00", {"Close": 10.0})
    b1 = Bar("2024-01-02T00:00:00+00:00", {"Close": 11.0})
    b2 = Bar("2024-01-03T00:00:00+00:00", {"Close": 12.0})
    bars: list[Bar] = []
    # Start empty (seen == 0), then append in place without rescanning the prefix.
    assert tracks._extend_track(history, ("k",), bars, extract) == []
    bars.append(b0)
    assert tracks._extend_track(history, ("k",), bars, extract) == [10.0]
    bars.extend([b1, b2])
    assert tracks._extend_track(history, ("k",), bars, extract) == [10.0, 11.0, 12.0]
    # Re-reading at unchanged length does zero extraction work.
    assert tracks._extend_track(history, ("k",), bars, extract) == [10.0, 11.0, 12.0]
    assert calls == [0, 1, 2]
    # Replacing the list (as Basis does on a split/revision) triggers a full extract.
    assert tracks._extend_track(history, ("k",), [b0, b1], extract) == [10.0, 11.0]
    assert calls == [0, 1, 2, 2]
    # Starting non-empty caches bars[0] as first so an in-place append only extracts the new tail.
    calls3: list[int] = []
    bars3 = [b0, b1]
    assert tracks._extend_track(
        history, ("k3",), bars3, lambda bs: calls3.append(len(bs)) or [1.0] * len(bs)
    ) == [1.0, 1.0]
    bars3.append(b2)
    assert tracks._extend_track(
        history, ("k3",), bars3, lambda bs: calls3.append(len(bs)) or [1.0] * len(bs)
    ) == [1.0, 1.0, 1.0]
    assert calls3 == [2, 1]
    # Mutating the tail object in place forces a full extract rather than trusting the prefix.
    bars2 = [b0, b1]
    tracks._extend_track(history, ("k2",), bars2, extract)
    bars2[1] = Bar("2024-01-02T00:00:00+00:00", {"Close": 99.0})
    assert tracks._extend_track(history, ("k2",), bars2, extract) == [10.0, 99.0]
    # Mutating the head object in place also forces a full extract.
    bars2[0] = Bar("2024-01-01T00:00:00+00:00", {"Close": 5.0})
    assert tracks._extend_track(history, ("k2",), bars2, extract) == [5.0, 99.0]
    # Shrinking the list in place also resets cleanly.
    bars2.pop()
    assert tracks._extend_track(history, ("k2",), bars2, extract) == [5.0]


def test_interpret_reuses_incremental_history_across_forward_bars():
    bars = [Bar((T0 + timedelta(days=i)).isoformat(), {"Close": 100.0 + i}) for i in range(10)]
    view: list[Bar] = []

    class Growing:
        series = {}  # noqa: RUF012

        def ticker(self, _ticker):
            return view

    rule = {
        "score": {"return": {"of": {"price": {"days": "weekdays"}}, "window": "two"}},
        "sizing": {"weights": "equal", "side": "long", "target_volatility": "vol", "window": "two"},
    }
    targets = interpreter.interpret(rule, ("AAA",), {"two": 2, "vol": 0.5})
    g = Growing()
    out = []
    for b in bars:
        view.append(b)
        out.append(targets(g, datetime.fromisoformat(b.time)))
    # Stepping bar by bar matches fresh uncached evaluation at the final bar.
    fresh = interpreter.interpret(rule, ("AAA",), {"two": 2, "vol": 0.5})
    assert out[-1] == pytest.approx(fresh(g, datetime.fromisoformat(bars[-1].time)))
    # Cross-sectional rank inside interpret() requires ctx.tickers to be wired through.
    rank_rule = {
        "score": {"rank": {"of": PRICE}},
        "sizing": {"weights": "score", "side": "long"},
    }
    rank_t = interpreter.interpret(rank_rule, ("A", "B"), {})
    from tests.test_spec import Fake

    assert rank_t(Fake({"A": [1.0, 2.0], "B": [1.0, 5.0]}), T0) == pytest.approx(
        {"A": 1 / 3, "B": 2 / 3}
    )


def test_sample_series_handles_return_zero_difference_and_compound_fallback(monkeypatch):
    prices = [100.0, 102.0, 105.0, 103.0, 108.0, 110.0, 112.0, 115.0, 118.0, 120.0, 122.0, 125.0]
    x1 = [float(i + 1) for i in range(12)]
    x2 = [float((i % 4) + 1) for i in range(12)]
    fred = {Source("fred", "X1"): x1, Source("fred", "X2"): x2}
    # Difference predictor exercises _sample_series("difference"); ratio exercises the fallback.
    diff_x = {
        "difference": {
            "a": {"series": {"dataset": "fred", "symbol": "X1"}},
            "b": {"series": {"dataset": "fred", "symbol": "X2"}},
        }
    }
    from tests.test_spec import Fake

    ctx = interpreter.Context(Fake({"A": prices}, fred), ("A",), FIT, ticker="A")
    real_value = interpreter.value
    value_calls: list[int] = []
    monkeypatch.setattr(
        interpreter, "value", lambda *a, **kw: value_calls.append(1) or real_value(*a, **kw)
    )
    diff_vals = interpreter._sample_series(diff_x, ctx, [0, 1, 2])
    assert value_calls == [] and diff_vals == pytest.approx([12.0 - 4.0, 11.0 - 3.0, 10.0 - 2.0])
    monkeypatch.setattr(interpreter, "value", real_value)
    ratio_x = {
        "ratio": {
            "a": {"series": {"dataset": "fred", "symbol": "X1"}},
            "b": {"series": {"dataset": "fred", "symbol": "X2"}},
        }
    }
    node = {
        "forecast": {
            "y": {"return": {"of": PRICE, "window": "ahead"}},
            "x": [diff_x, ratio_x],
            "window": "win",
            "ahead": "ahead",
            "step": "step",
        }
    }
    val = read(node, {"A": prices}, series=fred, parameters=FIT)
    assert np.isfinite(val)
    # Zero denominator inside return raises Short cleanly.
    bad_prices = [*prices[:6], 0.0, *prices[7:]]
    with pytest.raises(interpreter.Short):
        read(node, {"A": bad_prices}, series=fred, parameters=FIT)
    # Zero close inside _volatility raises Short and leaves book empty.
    params = {**P, "low": 0.01, "days": 3}
    assert (
        sized(
            {"A": 1.0},
            {"A": [10.0, 0.0, 10.0, 11.0, 12.0]},
            params,
            target_volatility="low",
            window="days",
        )
        == {}
    )
    # zscore works for window == 2 (not only >= 3).
    assert read({"zscore": {"of": PRICE, "window": "two"}}, {"A": [10.0, 12.0]}) == pytest.approx(
        1.0 / np.sqrt(2.0)
    )


def test_context_values_keys_separate_modes_and_persist_in_history():
    # Two inputs on the same bar list (weekdays vs all, and two series fields) must not collide.
    bars = [
        Bar("2024-01-05T00:00:00+00:00", {"Close": 10.0, "a": 1.0, "b": 2.0}),  # Friday
        Bar("2024-01-06T00:00:00+00:00", {"Close": 20.0, "a": 3.0, "b": 4.0}),  # Saturday
    ]
    src = Source("fred", "X")

    class FeedStub:
        series = {src: bars}  # noqa: RUF012

        def ticker(self, _t):
            return bars

    history: dict[tuple[str, ...], interpreter._Track] = {}
    ctx = interpreter.Context(FeedStub(), ("A",), {}, ticker="A", history=history)
    assert ctx.values("price", {}) == [10.0, 20.0]
    assert ctx.values("price", {"days": "weekdays"}) == [10.0]
    assert ctx.values("series", {"dataset": "fred", "symbol": "X", "field": "a"}) == [1.0, 3.0]
    assert ctx.values("series", {"dataset": "fred", "symbol": "X", "field": "b"}) == [2.0, 4.0]
    assert len(history) == 4
    # A second read with a new bar appended updates each history track independently.
    bars.append(Bar("2024-01-08T00:00:00+00:00", {"Close": 30.0, "a": 5.0, "b": 6.0}))
    ctx2 = interpreter.Context(FeedStub(), ("A",), {}, ticker="A", history=history)
    assert ctx2.values("price", {"days": "weekdays"}) == [10.0, 30.0]
    assert ctx2.values("series", {"dataset": "fred", "symbol": "X", "field": "b"}) == [
        2.0,
        4.0,
        6.0,
    ]
    assert len(history) == 4


def test_per_year_stamps_and_same_timestamp_feed_fast_paths():
    stamps = [(T0 + timedelta(days=i)).timestamp() for i in range(5)]
    assert bartime.per_year_stamps(stamps) == 252
    lines = _series(5)
    b = feed.Basis(lines, None)
    t = T0 + timedelta(days=20)
    first = b.at(t)
    second = b.at(t)
    assert first is second and first == basis(lines, t, None)
    s_lines = [
        {
            "time": (T0 + timedelta(days=i)).isoformat(),
            "values": {"event": 1.0},
            "seen_at": T0.isoformat(),
        }
        for i in range(5)
    ]
    sched = feed.Scheduled(s_lines, None)
    s1 = sched.at(t)
    s2 = sched.at(t)
    assert s1 is s2 and len(s1) == 5


def test_combined_shares_one_incremental_feed_across_holdings(monkeypatch):
    reg, p, records = _world(second=("AAA",))
    built: list[int] = []
    real_basis = feed.Basis
    monkeypatch.setattr(feed, "Basis", lambda r, d: built.append(1) or real_basis(r, d))
    targets = {
        "a": lambda d, _n: {"AAA": 1.0 if d.ticker("AAA") else 0.0},
        "b": lambda d, _n: {"AAA": 0.5 if d.ticker("AAA") else 0.0},
    }
    pol = portfolios.combined(reg, p, records, targets)
    t = datetime.fromisoformat(records[Source("prices", "AAA")][-1]["seen_at"])
    out = pol(t, {})
    assert out["AAA"] == pytest.approx(0.6 * 1.0 + 0.4 * 0.5)
    # Both holdings read AAA, yet only one Basis index was built across the shared feed.
    assert len(built) == 1
    # Windowed portfolio requests exactly window + 1 trailing closes from _tail_closes.
    needs: list[int] = []
    real_tail = portfolios._tail_closes
    monkeypatch.setattr(
        portfolios, "_tail_closes", lambda bs, n: needs.append(n) or real_tail(bs, n)
    )
    from dataclasses import replace as dc_replace

    pw = dc_replace(
        p,
        holdings=tuple(dc_replace(h, weight=None) for h in p.holdings),
        weighting="hrp",
        window=10,
    )
    portfolios.combined(reg, pw, records, targets)(t, {})
    assert needs == [11]
    # Missing records for a windowed portfolio default to () rather than None.
    const = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"AAA": 0.5}}
    assert portfolios.combined(reg, pw, {}, const)(t, {}) == {"AAA": pytest.approx(0.75)}
    # Custom feed must not allocate a scheduled incremental feed.
    sched_built: list[int] = []
    real_sched = portfolios.incremental_scheduled
    monkeypatch.setattr(
        portfolios, "incremental_scheduled", lambda: sched_built.append(1) or real_sched()
    )
    portfolios.combined(reg, p, records, targets, feed=lambda r, at, d: [])(t, {})
    assert sched_built == []


def test_book_series_handles_missing_short_and_zero_closes():
    assert portfolio_weights._book_series({"AAA": 1.0}, {}, window=3) is None
    assert (
        portfolio_weights._book_series({"AAA": 1.0}, {"AAA": [10.0, 11.0, 12.0]}, window=3) is None
    )
    assert (
        portfolio_weights._book_series({"AAA": 1.0}, {"AAA": [10.0, 0.0, 11.0, 12.0]}, window=3)
        is None
    )
    assert (
        portfolio_weights._book_series({"AAA": 1.0}, {"AAA": [10.0, 11.0, 0.0, 12.0]}, window=3)
        is None
    )
    arr = portfolio_weights._book_series({"AAA": 0.5}, {"AAA": [10.0, 11.0, 12.1]}, window=2)
    assert arr is not None and arr == pytest.approx([0.05, 0.05])
    active, empty = portfolio_weights.book_returns({"a": {}}, {}, window=3)
    assert active == [] and empty.shape == (3, 0)
    # An empty (cash) book before a live book is skipped, not treated as a loop stop.
    live_ids, live_mat = portfolio_weights.book_returns(
        {"cash": {}, "live": {"AAA": 1.0}}, {"AAA": [10.0, 11.0, 11.5]}, window=2
    )
    assert live_ids == ["live"] and live_mat.shape == (2, 1)


def test_a_track_built_from_no_bars_extends_in_place_when_bars_arrive():
    history: dict[tuple[str, ...], interpreter._Track] = {}
    bars: list[Bar] = []

    def extract(bs):
        return [b.values["Close"] for b in bs]

    first = tracks._extend_track(history, ("k",), bars, extract)
    bars.append(Bar("2024-01-05T00:00:00+00:00", {"Close": 10.0}))
    assert tracks._extend_track(history, ("k",), bars, extract) is first == [10.0]


def test_per_year_stamps_counts_every_day_for_a_series_with_saturday_bars():
    """A 24/7 series counts 365 days a year: 8,760 hourly bars or 365 daily bars (#2401)."""
    hourly = [(T0 + timedelta(hours=i)).timestamp() for i in range(24 * 14)]
    daily = [(T0 + timedelta(days=i)).timestamp() for i in range(28)]
    assert bartime.per_year_stamps(hourly) == 365 * 24
    assert bartime.per_year_stamps(daily) == 365
    weekly = [(T0 + timedelta(days=7 * i + 5)).timestamp() for i in range(8)]  # all Saturdays
    assert bartime.per_year_stamps(weekly) == 52


def test_per_year_stamps_keeps_the_session_count_for_a_weekday_series():
    """Weekday bars and an FX pair's Sunday open keep the session counts of PER_YEAR (#2401)."""
    weekdays = [(T0 + timedelta(days=i)).timestamp() for i in range(28) if i % 7 < 5]
    assert bartime.per_year_stamps(weekdays) == 252
    # An FX pair's hourly bars: Sunday 21:00 UTC to Friday 21:00 UTC, no Saturday bar.
    sunday = T0 - timedelta(days=1)  # 2023-12-31 21:00 UTC, a Sunday
    fx = [(sunday + timedelta(hours=i)).timestamp() for i in range(24 * 5)]
    assert bartime.per_year_stamps(fx) == 252 * 24  # not a US stock's 7 bars a day (#4248)


def _sessions(first: int, hours: int, days: int = 14) -> list[float]:
    """Hourly stamps of ``hours`` bars from hour ``first`` UTC on each weekday from a Monday."""
    monday = T0 - timedelta(hours=21)  # 2024-01-01 00:00 UTC
    starts = [monday + timedelta(days=i, hours=first) for i in range(days) if i % 7 < 5]
    return [(s + timedelta(hours=h)).timestamp() for s in starts for h in range(hours)]


def test_per_year_stamps_counts_the_bars_of_the_series_own_session():
    """An hourly count is 252 days of the session that the bars show (#4248)."""
    assert bartime.per_year_stamps(_sessions(14, 7)) == 252 * 7  # a US stock
    assert bartime.per_year_stamps(_sessions(8, 10)) == 252 * 10  # ICE cocoa
    # A CME future: Sunday 23:00 UTC to Friday 22:00 UTC, with no bar from 22:00 to 23:00.
    sunday = T0 + timedelta(days=6, hours=2)
    week = [sunday + timedelta(hours=i) for i in range(24 * 5 - 1)]
    future = [d.timestamp() for d in week if d.hour != 22]
    assert bartime.per_year_stamps(future) == 252 * 23


def test_session_bars_leaves_out_the_first_and_the_last_date():
    """A part of a session at either end doesn't count, and one whole date is enough."""
    bars = np.array(_sessions(14, 7, days=3))
    assert bartime.session_bars(bars[5:-6]) == 7.0  # 2 bars, a whole date of 7, then 1 bar
    assert bartime.session_bars(bars[5:14]) is None  # 2 bars and a date of 7 at the end
    assert bartime.session_bars(bars[:7]) is None
    # Dates of 7, 4, 5 and 7 bars: the median of the two inner dates is between them.
    uneven = np.concatenate([bars[:11], bars[14:19], bars[14:] + 86400.0])
    assert bartime.session_bars(uneven) == 4.5


def test_per_year_stamps_falls_back_to_a_stock_session_with_no_whole_date():
    """Bars on one or two dates show no whole session, so the table's 7 bars a day stand."""
    assert bartime.per_year_stamps(_sessions(0, 23, days=2)) == 252 * 7
    three_hours = [(T0 + timedelta(hours=3 * i)).timestamp() for i in range(24)]  # Monday on
    assert bartime.per_year_stamps(three_hours) == 252 * 8  # a gap of 3 hours is hourly
    four_hours = [(T0 + timedelta(hours=4 * i)).timestamp() for i in range(18)]
    assert bartime.per_year_stamps(four_hours) == 252  # not hourly, so the table's count


def test_per_year_stamps_at_the_saturday_share_and_the_gaps_bounds():
    """The share of 1/14 counts as every day, one stray Saturday doesn't, and gaps are bounds."""
    monday = T0 - timedelta(hours=21)  # 2024-01-01 00:00 UTC, a Monday
    days = [monday + timedelta(days=i) for i in range(28)]
    weekdays = [d for d in days if d.weekday() < 5]
    saturday = monday + timedelta(days=5)
    exact = sorted([*weekdays[:13], saturday])  # 1 Saturday in 14 bars
    assert bartime.per_year_stamps([d.timestamp() for d in exact]) == 365
    stray = sorted([*weekdays, saturday])  # 1 Saturday in 21 bars: a bad print
    assert bartime.per_year_stamps([d.timestamp() for d in stray]) == 252
    # A week from Sunday to Thursday at 00:00 UTC has no Saturday bar.
    sun_thu = [d for d in days if d.weekday() in (6, 0, 1, 2, 3)]
    assert bartime.per_year_stamps([d.timestamp() for d in sun_thu]) == 252
    three_hours = [(saturday + timedelta(hours=3 * i)).timestamp() for i in range(56)]
    assert bartime.per_year_stamps(three_hours) == 365 * 24  # a gap of 3 hours is hourly
    quarters = [(monday + timedelta(days=91 * i)).timestamp() for i in range(8)]
    assert bartime.per_year_stamps(quarters) == bartime.QUARTERS
